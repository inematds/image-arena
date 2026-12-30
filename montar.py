#!/usr/bin/env python3
"""Lê medidas.jsonl + imagens/ e monta index.html, mosaico.jpg e resumo.json.

  python3 montar.py                        todos os geradores com imagem desta cena
  python3 montar.py --motor codex,z-image  só os escolhidos

Sem a pasta imagens/ (ela não vai para o repositório), usa as cópias que já estão em grande/ e mini/."""
import argparse, hashlib, html, json, statistics as st, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from gerar import MARCA, copia, escolhe, pronta

RAIZ = Path(__file__).resolve().parent
P = json.loads((RAIZ / "prompts.json").read_text())
NOTAS = json.loads((RAIZ / "notas.json").read_text()) if (RAIZ / "notas.json").exists() else {}
USD = 0.005  # US$ por crédito do Kie (tabela oficial: 1 crédito = US$ 0,005)
MOTORES = [("codex-nativo", "Codex", "image_gen via gpt-6.2-sol"), ("agnes", "Agnes", "agnes-image-2.1-flash"),
           ("z-image", "Z-Image", "Kie · z-image"), ("muse-2", "Muse Image 2.0", "Kie · muse/image-2-0"),
           ("flux3-klein", "Flux 3 Klein", "Kie · flux-3/klein, 1K"), ("minimax-h3", "MiniMax H3", "Kie · minimax-h3, 1K"),
           ("seedream-5-flash", "Seedream 5 Flash", "Kie · seedream/5-flash, 1K")]
ap = argparse.ArgumentParser()
ap.add_argument("--motor", help="só estes geradores, separados por vírgula")
ESCOLHIDOS = escolhe(ap.parse_args().motor)
MOTORES = [m for m in MOTORES if m[0] in ESCOLHIDOS]
NOME = {m: n for m, n, _ in MOTORES}
br = lambda x, c=1: f"{x:,.{c}f}".replace(",", "·").replace(".", ",").replace("·", ".")

med = {}
for l in (RAIZ / "medidas.jsonl").read_text().splitlines():
    m = json.loads(l)
    if m["motor"] in NOME and (pronta(m) or (not m["ok"] and m.get("pedido") == MARCA.get(m["estilo"], "-"))):   # só desta cena
        med[(m["motor"], m["estilo"])] = m   # vale a última
# as notas falam de imagens que alguém olhou: qualquer medida diferente é outra rodada e elas somem
RODADA = hashlib.sha256(json.dumps(sorted((k, m.get("quando")) for k, m in med.items())).encode()).hexdigest()[:12]
if NOTAS and NOTAS.get("_rodada") != RODADA:
    print(f'notas.json é de outra rodada e ficou fora da página. Escreveu as suas? Ponha "_rodada": "{RODADA}"')
    NOTAS = {}

(RAIZ / "mini").mkdir(exist_ok=True)
(RAIZ / "grande").mkdir(exist_ok=True)
resumo = []
for mt, nome, modelo in MOTORES:
    ms = [med[(mt, e["id"])] for e in P["estilos"] if (mt, e["id"]) in med]
    ok = [m for m in ms if m["ok"]]
    if not ok:
        continue
    seg = [m["segundos"] for m in ok]
    cred = sum(m.get("creditos") or 0 for m in ms)
    resumo.append({"motor": mt, "nome": nome, "modelo": modelo, "ok": len(ok), "pedidas": len(ms), "mediana": st.median(seg), "min": min(seg),
                   "max": max(seg), "creditos": cred, "kie": mt not in ("codex-nativo", "agnes"),
                   "usd_img": cred * USD / len(ok), "usd_10": cred * USD, "tam": f"{ok[0]['largura']}×{ok[0]['altura']}",
                   "tams": sorted({f"{m['largura']}×{m['altura']}" for m in ok}), "kb": round(st.mean(m["kb"] for m in ok)),
                   "repeticoes": sum(m.get("tentativas", 1) - 1 for m in ms),
                   "tokens": round(st.mean((m.get("uso") or {}).get("input_tokens", 0) + (m.get("uso") or {}).get("output_tokens", 0) for m in ok))})
    for m in ok:
        if not (RAIZ / m["arquivo"]).exists():
            continue
        with Image.open(RAIZ / m["arquivo"]) as im:
            im = im.convert("RGB")
            im.save(RAIZ / "grande" / copia(mt, m["estilo"]), quality=88)
            im.thumbnail((640, 640), Image.LANCZOS)
            im.save(RAIZ / "mini" / copia(mt, m["estilo"]), quality=80)
(RAIZ / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1))

if not resumo:
    sys.exit("nenhuma imagem pronta em medidas.jsonl: rode o gerar.py primeiro")
# mosaico único: linha = estilo, coluna = gerador
W, H, T, L = 400, 225, 44, 210
def fonte(s):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", s)
    except OSError:
        return ImageFont.load_default(s)

o = Image.new("RGB", (L + W * len(resumo), T + H * len(P["estilos"])), "#0c0c10")
d = ImageDraw.Draw(o)
for c, r in enumerate(resumo):
    d.text((L + c * W + 10, 12), r["nome"], font=fonte(20), fill="#FACC15")
    for i, e in enumerate(P["estilos"]):
        f = RAIZ / "mini" / copia(r["motor"], e["id"])
        if med.get((r["motor"], e["id"]), {}).get("ok"):
            with Image.open(f) as im:
                o.paste(ImageOps.pad(im, (W - 6, H - 6), Image.LANCZOS, color="#0c0c10"), (L + c * W + 3, T + i * H + 3))
for i, e in enumerate(P["estilos"]):
    d.multiline_text((12, T + i * H + 90), e["nome"].replace(" ", "\n", 1), font=fonte(19), fill="#f4f4f5")
o.save(RAIZ / "mosaico.jpg", quality=86)

x = html.escape
pl = lambda n, um, varios: f"{n} {um if n == 1 else varios}"
tempo = lambda m: f"{br(m['segundos'])} s" + (f"; {br(m['segundos_total'])} s com a repetição" if m.get("tentativas", 1) > 1 else "")
maxs = max(r["mediana"] for r in resumo)
linhas = ""
for r in resumo:
    custo = (f"<b>US$ {br(r['usd_img'], 4)}</b><small>{br(r['creditos'] / r['ok'], 2)} créditos</small>" if r["kie"] else
             f"<b>Assinatura</b><small>cerca de {br(r['tokens'] / 1000, 0)} mil tokens registrados por imagem</small>" if r["motor"] == "codex-nativo" else "<b>US$ 0</b><small>API gratuita</small>")
    dez = f"US$ {br(r['usd_10'], 3)}" if r["kie"] else "—" if r["motor"] == "codex-nativo" else "US$ 0"
    linhas += (f"<tr><th scope=row>{x(r['nome'])}<small>{x(r['modelo'])}</small></th>"
               f"<td data-l='Tempo do pedido que deu certo'><b>{br(r['mediana'])} s</b><i style='--p:{r['mediana'] / maxs * 100:.0f}%'></i></td>"
               f"<td data-l='Menor e maior tempo do pedido que deu certo'>{br(r['min'])} a {br(r['max'])} s</td><td data-l='Custo por imagem'>{custo}</td><td data-l='Custo total'>{dez}</td><td data-l='Tamanho'>{' e '.join(r['tams'])}</td>"
               f"<td data-l='Geradas'>{r['ok']} de {len(P['estilos'])}{'<small>1 pedido repetido</small>' if r['repeticoes'] == 1 else '<small>%d pedidos repetidos</small>' % r['repeticoes'] if r['repeticoes'] else ''}</td>{'<td class=nota>' + x(NOTAS.get(r['motor'], '')) + '</td>' if NOTAS else ''}</tr>")
secoes = ""
for e in P["estilos"]:
    figs = ""
    for r in resumo:
        m = med.get((r["motor"], e["id"]))
        if m and m["ok"]:
            n = copia(r["motor"], e["id"])
            figs += (f"<figure><button data-g='grande/{n}' data-t='{x(r['nome'])} · {x(e['nome'])} · {tempo(m)}'>"
                     f"<img src='mini/{n}' alt='{x(e['nome'])} gerada por {x(r['nome'])}' loading=lazy width=640 height=360></button>"
                     f"<figcaption>{x(r['nome'])}<span>{tempo(m)}</span></figcaption></figure>")
        else:
            figs += f"<figure class=falha><div>Não gerou</div><figcaption>{x(r['nome'])}</figcaption></figure>"
    secoes += f"<section><h3>{x(e['nome'])}</h3><div class=grade>{figs}</div><details><summary>Pedido deste estilo (prompt, em inglês)</summary><p lang=en>{x(e['en'] + ' ' + P['cena'])}</p></details></section>"

titulo = f"{P['titulo']} em {pl(len(resumo), 'gerador', 'geradores')} e {pl(len(P['estilos']), 'estilo', 'estilos')}"
total = sum(r["ok"] for r in resumo)
obs = "".join(f"<li>{x(t)}</li>" for t in NOTAS.get("_observacoes", []))
(RAIZ / "index.html").write_text(f"""<!doctype html><html lang=pt-BR><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Image Arena: {x(titulo)}</title>
<link rel=preconnect href=https://fonts.googleapis.com><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Sora:wght@600;800&display=swap" rel=stylesheet>
<style>
:root{{--bg:#0c0c10;--painel:#15151b;--line:#2a2a33;--ink:#f4f4f5;--mut:#a9a9b4;--marca:#FACC15}}
*{{box-sizing:border-box}}.topo{{display:flex;flex-wrap:wrap;gap:8px 22px;margin-bottom:34px}}.topo a{{color:var(--marca);font-weight:600;padding:4px 0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
main{{max-width:1720px;margin:auto;padding:40px 24px 80px}}h1,h2,h3{{font-family:Sora,system-ui,sans-serif;line-height:1.15;text-wrap:balance}}
h1{{font-size:clamp(1.9rem,4vw,3rem);margin:0 0 12px}}h2{{font-size:1.5rem;margin:52px 0 16px}}h3{{font-size:1.1rem;margin:30px 0 10px}}
p,li{{max-width:74ch}}.sub,li{{color:var(--mut)}}.rola{{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:var(--painel)}}
table{{border-collapse:collapse;width:100%;min-width:1080px;font-variant-numeric:tabular-nums}}th,td{{text-align:left;padding:13px 16px;border-top:1px solid var(--line);vertical-align:top;font-size:.95rem}}
thead th{{border:0;color:var(--mut);font-weight:600;font-size:.88rem}}tbody th{{font-weight:600;white-space:nowrap}}small{{display:block;color:var(--mut);font-weight:400;font-size:.875rem}}
td i{{display:block;height:5px;margin-top:8px;border-radius:3px;background:linear-gradient(90deg,var(--marca) var(--p),var(--line) var(--p));min-width:110px}}.nota{{min-width:260px;color:var(--mut)}}
.grade{{display:grid;gap:10px;grid-template-columns:repeat({len(resumo)},minmax(0,1fr))}}@media(max-width:1100px){{.grade{{grid-template-columns:repeat(auto-fill,minmax(155px,1fr))}}main{{padding:28px 16px 60px}}}}
@media(max-width:760px){{table{{min-width:0}}thead{{display:none}}tr{{display:block;padding:14px 16px;border-top:1px solid var(--line)}}tbody tr:first-child{{border:0}}tbody th,td{{display:block;border:0;padding:3px 0}}tbody th{{font-size:1.1rem}}td[data-l]::before{{content:attr(data-l) ': ';color:var(--mut)}}td small{{display:inline;margin-left:8px}}.nota{{min-width:0;padding-top:8px}}}}
figure{{margin:0;min-width:0}}figure button{{all:unset;display:block;width:100%;cursor:zoom-in;border-radius:10px;overflow:hidden}}figure button:focus-visible{{outline:3px solid var(--marca);outline-offset:2px}}
figure img,.falha div{{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#08080b}}.falha div{{display:grid;place-items:center;border:1px dashed var(--line);border-radius:10px;color:var(--mut)}}
figcaption{{display:flex;justify-content:space-between;gap:8px;font-size:.875rem;padding:5px 2px 0;flex-wrap:wrap}}figcaption span{{color:var(--mut)}}
details{{margin-top:8px;color:var(--mut);font-size:.9rem}}summary{{cursor:pointer}}
dialog{{border:0;padding:0;background:transparent;max-width:96vw;color:var(--ink)}}dialog::backdrop{{background:#000d}}dialog img{{display:block;max-width:96vw;max-height:84vh;border-radius:12px}}
.barra{{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 2px}}.barra button{{background:var(--marca);color:#1a1206;border:0;border-radius:10px;padding:8px 14px;font:600 .95rem Inter,sans-serif;cursor:pointer}}
</style></head><body><main>
<nav class=topo><a href="https://inema.club">INEMA.CLUB</a><a href="guia/">Guia: qual gerador usar</a><a href="https://github.com/inematds/image-arena">GitHub</a></nav>
<h1>{x(titulo)}</h1>
<p class=sub>{total} imagens. Em cada estilo, todos receberam o mesmo pedido, em formato 16:9 (tela larga). A reescrita automática do texto foi desligada nos geradores que têm essa opção. Cena: {x(P['cena_pt'])}</p>
<h2>Tempo e custo</h2><div class=rola><table><thead><tr><th>Gerador<th>Tempo do pedido que deu certo (mediana)<th>Menor e maior tempo do pedido que deu certo<th>Custo por imagem<th>Custo total<th>Tamanho<th>Geradas{'<th>O que vi nas imagens' if NOTAS else ''}</tr></thead><tbody>{linhas}</tbody></table></div>
<ul>{obs}</ul>
<h2>Mosaico</h2><p class=sub>Clique em uma imagem para ampliar. As setas do teclado passam para a próxima.</p>{secoes}
</main><dialog><img alt=""><div class=barra><span></span><div><button data-d=-1>Anterior</button> <button data-d=1>Próxima</button> <button data-f>Fechar</button></div></div></dialog>
<script>
const b=[...document.querySelectorAll('figure button')],D=document.querySelector('dialog'),I=D.querySelector('img'),S=D.querySelector('.barra span');let k=0;
const v=n=>{{k=(n+b.length)%b.length;I.src=b[k].dataset.g;I.alt=S.textContent=b[k].dataset.t}};
b.forEach((e,i)=>e.onclick=()=>{{v(i);D.showModal()}});
D.onclick=e=>{{if(e.target===D||'f' in e.target.dataset)D.close();else if(e.target.dataset.d)v(k+ +e.target.dataset.d)}};
D.onkeydown=e=>{{if(e.key==='ArrowRight')v(k+1);if(e.key==='ArrowLeft')v(k-1)}};
</script></body></html>""")
for r in resumo:
    print(f"{r['nome']:17} {r['ok']:2}/10  med {r['mediana']:6.1f}s  {r['min']:.1f}-{r['max']:.1f}  cred {r['creditos']:.2f}  US$/img {r['usd_img']:.4f}  {r['tams']}  rep {r['repeticoes']}  tok {r['tokens']}")
