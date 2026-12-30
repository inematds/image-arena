"""python3 -m unittest discover testes  (não gera imagem nem gasta crédito)"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import gerar

P = json.loads((RAIZ / "prompts.json").read_text())


class Arena(unittest.TestCase):
    def test_estilos_unicos(self):
        ids = [e["id"] for e in P["estilos"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_prompt_cabe_no_menor_limite(self):  # o Z-Image aceita até 1000 caracteres
        for e in P["estilos"]:
            self.assertLessEqual(len(e["en"] + " " + P["cena"]), 1000, e["id"])

    def test_todo_modelo_do_kie_tem_preco(self):
        self.assertEqual(set(gerar.KIE), set(gerar.PRECO))

    def test_reescrita_desligada_onde_ha_opcao(self):
        self.assertIs(gerar.KIE["flux3-klein"][1]["enhance_prompt"], False)
        self.assertIs(gerar.KIE["minimax-h3"][1]["expand_prompt"], False)

    def test_chave_vem_do_ambiente_ou_do_arquivo(self):
        velho = dict(os.environ)
        try:
            os.environ.pop("X_CHAVE", None)
            with tempfile.NamedTemporaryFile("w", suffix=".env") as f:
                f.write("X_CHAVE='abc'\n"); f.flush()
                os.environ["IMAGE_ARENA_ENV"] = f.name
                self.assertEqual(gerar.chave("X_CHAVE"), "abc")
                os.environ["X_CHAVE"] = "do-ambiente"
                self.assertEqual(gerar.chave("X_CHAVE"), "do-ambiente")
        finally:
            os.environ.clear(); os.environ.update(velho)

    def test_simular_nao_grava_nada(self):
        antes = (RAIZ / "medidas.jsonl").read_bytes()
        r = subprocess.run([sys.executable, str(RAIZ / "gerar.py"), "--simular", "--refazer"], capture_output=True, text=True, timeout=30,
                           env={**os.environ, "KIE_API_KEY": "teste", "AGNES_API_KEY": "teste"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("total no Kie: 84.40 créditos", r.stdout)
        self.assertEqual(antes, (RAIZ / "medidas.jsonl").read_bytes())

    def test_gerador_sem_acesso_e_pulado(self):
        env = {k: v for k, v in os.environ.items() if k not in ("KIE_API_KEY", "AGNES_API_KEY", "IMAGE_ARENA_ENV")}
        with tempfile.TemporaryDirectory() as d:
            for a in ("gerar.py", "prompts.json"):
                shutil.copy(RAIZ / a, d)
            r = subprocess.run([sys.executable, "gerar.py", "--simular", "--motor", "agnes,z-image"], cwd=d, env=env, capture_output=True, text=True, timeout=30)
        self.assertIn("pulando agnes: falta a chave AGNES_API_KEY", r.stdout)
        self.assertNotEqual(r.returncode, 0)

    def test_outra_cena_nao_herda_o_exemplo(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for a in ("montar.py", "gerar.py", "notas.json", "medidas.jsonl"):
                shutil.copy(RAIZ / a, d)
            e = P["estilos"][0]
            (d / "prompts.json").write_text(json.dumps({"titulo": "O mesmo barco", "cena": "A boat.", "cena_pt": "Um barco.", "estilos": [e]}))
            pedido = hashlib.sha256((e["en"] + " A boat.").encode()).hexdigest()[:12]
            linhas = (d / "medidas.jsonl").read_text()   # as medidas da raposa continuam no arquivo e não podem entrar
            (d / "imagens").mkdir()
            Image.new("RGB", (640, 360), "blue").save(d / "imagens/a.png")
            (d / "medidas.jsonl").write_text(linhas + json.dumps({"motor": "agnes", "pedido": pedido, "estilo": "01-foto", "ok": True, "segundos": 9, "segundos_total": 9, "tentativas": 1,
                                                         "largura": 640, "altura": 360, "kb": 1, "arquivo": "imagens/a.png"}) + "\n")
            r = subprocess.run([sys.executable, "montar.py"], cwd=d, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            h = (d / "index.html").read_text()
        self.assertIn("O mesmo barco em 1 gerador e 1 estilo", h)
        for velho in ("raposa", "29/12/2026", "MiniMax", "O que vi"):
            self.assertNotIn(velho, h)

    def test_mesma_cena_com_menos_geradores_esconde_as_notas(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for a in ("montar.py", "gerar.py", "notas.json", "prompts.json"):
                shutil.copy(RAIZ / a, d)
            for a in ("grande", "mini"):
                shutil.copytree(RAIZ / a, d / a)
            so = [l for l in (RAIZ / "medidas.jsonl").read_text().splitlines() if '"motor": "agnes"' in l]
            (d / "medidas.jsonl").write_text("\n".join(so) + "\n")
            r = subprocess.run([sys.executable, "montar.py"], cwd=d, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            h = (d / "index.html").read_text()
        self.assertIn("em 1 gerador e 10 estilos", h)
        for velho in ("84,4", "O que vi", "Seedream"):
            self.assertNotIn(velho, h)

    def test_voltar_a_uma_cena_nao_mostra_a_imagem_de_outra(self):
        nomes = set()
        for cena in ("A boat.", "A tree."):
            with tempfile.TemporaryDirectory() as d:
                shutil.copy(RAIZ / "gerar.py", d)
                (Path(d) / "prompts.json").write_text(json.dumps({**P, "cena": cena}))
                nomes.add(subprocess.run([sys.executable, "-c", "import gerar; print(gerar.copia('agnes', '01-foto'))"], cwd=d, capture_output=True, text=True).stdout)
        self.assertEqual(len(nomes), 2)
        velho = dict(os.environ)
        with tempfile.TemporaryDirectory() as d:   # medida desta cena, mas sem a imagem: não conta como pronta
            for a in ("gerar.py", "prompts.json", "medidas.jsonl"):
                shutil.copy(RAIZ / a, d)
            r = subprocess.run([sys.executable, "gerar.py", "--simular", "--motor", "z-image"], cwd=d, env={**velho, "KIE_API_KEY": "teste"}, capture_output=True, text=True)
        self.assertIn("total no Kie: 8.00", r.stdout)

    def test_montar_so_os_escolhidos(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for a in ("montar.py", "gerar.py", "notas.json", "prompts.json", "medidas.jsonl"):
                shutil.copy(RAIZ / a, d)
            for a in ("grande", "mini"):
                shutil.copytree(RAIZ / a, d / a)
            r = subprocess.run([sys.executable, "montar.py", "--motor", "codex,agnes"], cwd=d, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            h = (d / "index.html").read_text()
        self.assertIn("em 2 geradores e 10 estilos", h)
        for velho in ("84,4", "O que vi", "Seedream"):
            self.assertNotIn(velho, h)

    def test_trocar_a_cena_pede_tudo_de_novo_e_repetido_nao_dobra(self):
        with tempfile.TemporaryDirectory() as d:
            for a in ("gerar.py", "medidas.jsonl"):
                shutil.copy(RAIZ / a, d)
            shutil.copytree(RAIZ / "grande", Path(d) / "grande")
            env = {**os.environ, "KIE_API_KEY": "teste"}
            roda = lambda: subprocess.run([sys.executable, "gerar.py", "--simular", "--motor", "z-image,z-image"], cwd=d, env=env, capture_output=True, text=True, timeout=30).stdout
            (Path(d) / "prompts.json").write_text(json.dumps(P))
            self.assertIn("total no Kie: 0.00", roda())   # mesma cena: nada a pagar
            (Path(d) / "prompts.json").write_text(json.dumps({**P, "cena": "A boat."}))
            self.assertIn("total no Kie: 8.00", roda())   # cena nova: 10 imagens, uma vez só

    def test_pagina_tem_todas_as_imagens(self):
        h = (RAIZ / "index.html").read_text()
        arqs = set(re.findall(r"(?:mini|grande)/[a-z0-9-]+\.jpg", h))
        self.assertEqual(len(arqs), 140)
        self.assertEqual([a for a in arqs if not (RAIZ / a).exists()], [])


if __name__ == "__main__":
    unittest.main()
