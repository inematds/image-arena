#!/usr/bin/env python3
"""image-arena: mesma cena, 10 estilos, 7 geradores. Mede tempo, custo e tamanho de cada imagem.

  python3 gerar.py --simular         mostra quantas imagens e quantos créditos, sem gerar nada
  python3 gerar.py --teste           1 imagem por gerador (valida chaves, download e medição)
  python3 gerar.py                   o resto (pula o que já está pronto em medidas.jsonl)
  python3 gerar.py --motor agnes     só um gerador, ou vários: --motor codex,z-image

Gerador sem acesso (falta a chave ou o Codex instalado) é pulado, com aviso.

Chaves: KIE_API_KEY e AGNES_API_KEY no ambiente, num .env nesta pasta ou no arquivo apontado por IMAGE_ARENA_ENV.
O Codex usa a assinatura (codex login), sem chave.

Os 7 geradores correm em paralelo entre si; dentro de cada um é uma imagem por vez, para o tempo ser comparável.
"""
import argparse, hashlib, io, json, os, shutil, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parent
IMGS = RAIZ / "imagens"
LOG = RAIZ / "medidas.jsonl"
P = json.loads((RAIZ / "prompts.json").read_text())
TETO_KIE = 130.0   # créditos por rodada; o Kie para se passar disso
UA = "image-arena/1.0"
trava = threading.Lock()


def texto(e):
    """O pedido completo de um estilo: a técnica + a cena."""
    return e["en"] + " " + P["cena"]


def marca(e):
    """Identifica o pedido. Mudou a cena ou o estilo, muda a marca, e a medida antiga deixa de valer para ele."""
    return hashlib.sha256(texto(e).encode()).hexdigest()[:12]


MARCA = {e["id"]: marca(e) for e in P["estilos"]}


def copia(motor, estilo):
    """Nome das cópias em grande/ e mini/. Leva a marca do pedido: uma cena nunca apaga a imagem de outra."""
    return f"{motor}-{estilo}-{MARCA[estilo]}.jpg"


def escolhe(lista):
    """--motor codex,z-image -> nomes internos, sem repetir (gerador citado duas vezes não cobra em dobro)."""
    todos = ["codex-nativo", "agnes", *KIE]
    pedidos = ["codex-nativo" if m.strip() == "codex" else m.strip() for m in lista.split(",")] if lista else todos
    if set(pedidos) - set(todos):
        sys.exit(f"gerador desconhecido: {', '.join(sorted(set(pedidos) - set(todos)))}. Opções: codex, agnes, {', '.join(KIE)}")
    return list(dict.fromkeys(pedidos))


def pronta(m):
    """A medida vale se é desta cena e a imagem dela ainda existe."""
    return bool(m["ok"] and m["estilo"] in MARCA and m.get("pedido") == MARCA[m["estilo"]]
                and ((RAIZ / m["arquivo"]).exists() or (RAIZ / "grande" / copia(m["motor"], m["estilo"])).exists()))

# créditos por imagem na tabela do Kie em 29/12/2026 (1 crédito = US$ 0,005)
PRECO = {"z-image": 0.8, "muse-2": 1.0, "flux3-klein": 1.6, "minimax-h3": 1.8, "seedream-5-flash": 3.24}
KIE = {  # id local -> (model, parâmetros além de prompt e aspect_ratio)
    "z-image": ("z-image", {}),
    "muse-2": ("muse/image-2-0", {"resolution": "1K"}),
    "flux3-klein": ("flux-3/klein-text-to-image", {"resolution": "1K", "output_format": "png", "num_images": 1, "enhance_prompt": False}),
    "minimax-h3": ("minimax-h3/text-to-image", {"resolution": "1K", "output_format": "png", "expand_prompt": False}),
    "seedream-5-flash": ("seedream/5-flash-text-to-image", {"size": "1K", "output_format": "png"}),
}


def chave(nome):
    if os.environ.get(nome):
        return os.environ[nome].strip()
    for arq in (os.environ.get("IMAGE_ARENA_ENV"), RAIZ / ".env"):
        if arq and Path(arq).expanduser().is_file():
            for l in Path(arq).expanduser().read_text().splitlines():
                if l.startswith(nome + "="):
                    return l.split("=", 1)[1].strip().strip("'\"")
    raise RuntimeError(f"chave {nome} não encontrada: ponha no ambiente ou no arquivo .env")


def falta(motor):
    """O que falta para usar este gerador, ou '' se está tudo certo."""
    if motor == "codex-nativo":
        return "" if shutil.which("codex") else "o Codex não está instalado"
    nome = "AGNES_API_KEY" if motor == "agnes" else "KIE_API_KEY"
    try:
        return "" if chave(nome) else f"{nome} vazia"
    except RuntimeError:
        return f"falta a chave {nome}"


def http(url, corpo=None, token=None, timeout=60):
    h = {"User-Agent": UA}
    if token:
        h["Authorization"] = "Bearer " + token
    if corpo is not None:
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=json.dumps(corpo).encode() if corpo is not None else None, headers=h)
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return x.read()


def grava(motor, estilo, dados, blob=None):
    m = {"motor": motor, "estilo": estilo, "pedido": MARCA.get(estilo), "quando": time.strftime("%Y-%m-%d %H:%M:%S"), **dados}
    if blob:
        with Image.open(io.BytesIO(blob)) as im:
            m["largura"], m["altura"], fmt = im.width, im.height, im.format.lower()
        d = IMGS / motor
        d.mkdir(parents=True, exist_ok=True)
        arq = d / f"{estilo}-{MARCA.get(estilo, 'teste')}.{'jpg' if fmt == 'jpeg' else fmt}"
        arq.write_bytes(blob)
        m["arquivo"], m["kb"], m["ok"] = str(arq.relative_to(RAIZ)), len(blob) // 1024, True
    else:
        m["ok"] = False
    with trava:
        with LOG.open("a") as f:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print(("ok   " if m["ok"] else "FALHA"), motor, estilo, f"{m.get('segundos', 0):.1f}s", m.get("creditos", ""), m.get("erro", ""), flush=True)


def codex(estilo, prompt):
    pedido = ("Use a ferramenta de geração de imagem (image_gen) para criar UMA imagem horizontal widescreen 16:9, tamanho 1672x941. "
              "Passe o texto abaixo como prompt, sem reescrever. Copie o arquivo original que a ferramenta gerou para ./arte.png neste "
              "diretório, sem recortar, redimensionar nem converter. Responda só 'ok'.\n\nImagem: " + prompt)
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    env["PATH"] = f"{Path.home()}/.npm-global/bin:{env.get('PATH', '')}"
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="arena-codex-") as d:
        try:
            r = subprocess.run(["codex", "exec", "--json", "--skip-git-repo-check", "--ephemeral", "-s", "workspace-write", "-"],
                               input=pedido, cwd=d, env=env, capture_output=True, text=True, timeout=900)
            erro = (r.stderr or r.stdout)[-300:]
        except subprocess.TimeoutExpired:
            r, erro = None, "timeout de 900 s"
        seg = time.time() - t0
        uso = {}
        for l in (r.stdout.splitlines() if r else []):
            try:
                uso = json.loads(l).get("usage") or uso
            except (ValueError, AttributeError):
                pass
        arte = Path(d) / "arte.png"
        base = {"segundos": seg, "segundos_total": seg, "tentativas": 1, "uso": uso}
        if arte.exists():
            grava("codex-nativo", estilo, base, arte.read_bytes())
        else:
            grava("codex-nativo", estilo, {**base, "erro": erro})


def agnes(estilo, prompt):
    k = chave("AGNES_API_KEY")
    corpo = {"model": "agnes-image-2.1-flash", "prompt": prompt, "size": "1312x736", "extra_body": {"response_format": "url"}}
    ini, erros = time.time(), []
    for t in range(1, 8):
        t0 = time.time()
        try:
            u = json.loads(http("https://apihub.agnes-ai.com/v1/images/generations", corpo, k, 400))["data"][0]["url"]
            blob = http(u, timeout=180)
            return grava("agnes", estilo, {"segundos": time.time() - t0, "segundos_total": time.time() - ini, "tentativas": t, "erros": erros}, blob)
        except urllib.error.HTTPError as e:
            erros.append(f"HTTP {e.code}")
            if e.code == 400:
                break
        except Exception as e:
            erros.append(str(e)[:120])
        time.sleep(4 * t)
    grava("agnes", estilo, {"segundos": 0, "segundos_total": time.time() - ini, "tentativas": len(erros), "erros": erros, "erro": erros[-1]})


def gasto_kie():
    """Créditos gastos nesta rodada (as linhas que já existiam no começo não contam)."""
    return sum(m.get("creditos") or 0 for m in lidas()[JA_TINHA:] if m["motor"] in KIE)


def kie(motor, estilo, prompt):
    if gasto_kie() > TETO_KIE:
        return grava(motor, estilo, {"erro": "teto de créditos atingido"})
    k = chave("KIE_API_KEY")
    modelo, extra = KIE[motor]
    ini, erros, cred = time.time(), [], 0.0
    for t in range(1, 4):
        t0 = time.time()
        try:
            r = json.loads(http("https://api.kie.ai/api/v1/jobs/createTask", {"model": modelo, "input": {"prompt": prompt, "aspect_ratio": "16:9", **extra}}, k))
            if r.get("code") != 200:
                erros.append(f"{r.get('code')} {r.get('msg')}"[:200])
                if r.get("code") in (401, 402, 422):
                    break
                time.sleep(4 * t)
                continue
            tid = r["data"]["taskId"]
            while True:
                if time.time() - t0 > 600:
                    raise TimeoutError("600 s sem resposta")
                time.sleep(1)
                try:
                    d = json.loads(http("https://api.kie.ai/api/v1/jobs/recordInfo?taskId=" + tid, token=k))["data"]
                except (urllib.error.URLError, TimeoutError):
                    continue
                if d and d.get("state") in ("success", "fail"):
                    break
            cred += float(d.get("creditsConsumed") or 0)
            if d["state"] == "fail":
                erros.append(str(d.get("failMsg") or d.get("failCode"))[:200])
                continue
            blob = http(json.loads(d["resultJson"])["resultUrls"][0], timeout=180)
            serv = (d["completeTime"] - d["createTime"]) / 1000 if d.get("completeTime") and d.get("createTime") else None
            return grava(motor, estilo, {"segundos": time.time() - t0, "segundos_total": time.time() - ini, "segundos_servidor": serv,
                                         "tentativas": t, "creditos": cred, "modelo": modelo, "task": tid, "erros": erros}, blob)
        except Exception as e:
            erros.append(f"{type(e).__name__}: {e}"[:200])
            time.sleep(4 * t)
    grava(motor, estilo, {"segundos_total": time.time() - ini, "tentativas": len(erros), "creditos": cred, "erros": erros, "erro": erros[-1]})


def lidas():
    return [json.loads(l) for l in LOG.read_text().splitlines()] if LOG.exists() else []


JA_TINHA = len(lidas())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teste", action="store_true")
    ap.add_argument("--simular", action="store_true", help="mostra a conta e sai, sem gerar")
    ap.add_argument("--motor", help="só este gerador, ou vários separados por vírgula")
    ap.add_argument("--refazer", action="store_true", help="gera de novo o que já está pronto (vale a última medida)")
    a = ap.parse_args()
    MOTORES = []
    for m in escolhe(a.motor):
        motivo = falta(m)
        if motivo:
            print(f"pulando {m}: {motivo}")
        else:
            MOTORES.append(m)
    if not MOTORES:
        sys.exit("nenhum gerador disponível: instale o Codex ou ponha uma chave no .env")
    prontos = {(m["motor"], m["estilo"]) for m in lidas() if pronta(m) and not a.refazer}
    estilos = P["estilos"][:1] if a.teste else P["estilos"]

    if a.simular:
        total = 0
        for mt in MOTORES:
            n = sum((mt, e["id"]) not in prontos for e in estilos)
            cred = n * PRECO.get(mt, 0)
            total += cred
            print(f"{mt:17} {n:3} imagem(ns)  " + (f"{cred:6.2f} créditos (US$ {cred * 0.005:.3f})" if mt in KIE else "não usa crédito do Kie" + ("; gasta cota do plano" if mt == "codex-nativo" else "")) + ("" if n else "  (já prontas para esta cena)"))
        print(f"total no Kie: {total:.2f} créditos (US$ {total * 0.005:.3f}). Nada foi gerado.")
        return

    def fila(motores):
        for mt in motores:
            for e in estilos:
                if (mt, e["id"]) in prontos:
                    continue
                prompt = texto(e)
                try:
                    {"codex-nativo": codex, "agnes": agnes}[mt](e["id"], prompt) if mt in ("codex-nativo", "agnes") else kie(mt, e["id"], prompt)
                except Exception as x:
                    grava(mt, e["id"], {"erro": f"{type(x).__name__}: {x}"[:200]})

    ts = [threading.Thread(target=fila, args=(g,)) for g in [[m] for m in MOTORES]]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print("créditos Kie:", gasto_kie())


if __name__ == "__main__":
    main()
