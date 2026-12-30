"""python3 -m unittest discover testes  (não gera imagem nem gasta crédito)"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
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
            for a in ("montar.py", "notas.json"):
                shutil.copy(RAIZ / a, d)
            (d / "prompts.json").write_text(json.dumps({"titulo": "O mesmo barco", "cena": "A boat.", "cena_pt": "Um barco.", "estilos": [P["estilos"][0]]}))
            (d / "imagens").mkdir()
            Image.new("RGB", (640, 360), "blue").save(d / "imagens/a.png")
            (d / "medidas.jsonl").write_text(json.dumps({"motor": "agnes", "estilo": "01-foto", "ok": True, "segundos": 9, "segundos_total": 9, "tentativas": 1,
                                                         "largura": 640, "altura": 360, "kb": 1, "arquivo": "imagens/a.png"}) + "\n")
            r = subprocess.run([sys.executable, "montar.py"], cwd=d, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            h = (d / "index.html").read_text()
        self.assertIn("O mesmo barco em 1 gerador e 1 estilo", h)
        for velho in ("raposa", "29/12/2026", "MiniMax", "O que vi"):
            self.assertNotIn(velho, h)

    def test_pagina_tem_todas_as_imagens(self):
        h = (RAIZ / "index.html").read_text()
        arqs = set(re.findall(r"(?:mini|grande)/[a-z0-9-]+\.jpg", h))
        self.assertEqual(len(arqs), 140)
        self.assertEqual([a for a in arqs if not (RAIZ / a).exists()], [])


if __name__ == "__main__":
    unittest.main()
