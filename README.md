# Image Arena

[![Image Arena: qual gerador de imagem combina com você?](guia/assets/banner.jpg)](https://inematds.github.io/image-arena/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você só descobre se um gerador de imagem serve depois de gastar tempo ou dinheiro nele. O Image Arena mostra a mesma raposa pedida a **7 geradores**, em **10 estilos**, com o tempo e o preço de cada um. É para quem cria imagem com IA para post, aula ou negócio e não sabe em qual gerador gastar. Para comparar, basta abrir a página. Para repetir o teste com a sua cena, você precisa do Python e de acesso a pelo menos um dos geradores.

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/image-arena/guia/** · As 70 imagens: **https://inematds.github.io/image-arena/** · Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)**

[![As 70 imagens em um mosaico](mosaico.jpg)](https://inematds.github.io/image-arena/)

## O resultado de 29/12/2026

| Gerador | Tempo do pedido que deu certo | Preço por imagem | Cuidado |
|---|---|---|---|
| Codex | 46,7 s | cota da assinatura | não seguiu o formato 16:9 (tela larga) |
| Agnes | 12,8 s | US$ 0 | fundo de foto no recorte de papel |
| Z-Image (Kie) | 8,6 s | US$ 0,0040 | rua clara demais |
| Muse Image 2.0 (Kie) | 37,1 s | US$ 0,0050 | acrescenta objetos |
| Flux 3 Klein (Kie) | 18,4 s | US$ 0,0080 | cores apagadas |
| MiniMax H3 (Kie) | 5,5 s | US$ 0,0090 | às vezes deforma |
| Seedream 5 Flash (Kie) | 18,1 s | US$ 0,0162 | o mais caro dos cinco |

O tempo é a mediana de 10 imagens, do pedido que deu certo até o arquivo salvo. Duas imagens precisaram de um segundo pedido e a espera total foi maior: 95,2 s no anime da Muse e 45,2 s na animação 3D do Seedream. Os cinco do Kie são os mais baratos para pedir uma imagem por vez. É uma medição de um dia só, com uma imagem por estilo. A coluna "Cuidado" é opinião de quem olhou, não nota.

## Peça para a sua IA

Abra o Claude Code ou o Codex numa pasta sua e cole:

```text
Leia o repositório https://github.com/inematds/image-arena (o README, o prompts.json e o gerar.py). Me explique em linguagem simples o que ele compara e quanto pode custar. Não instale, não gere e não gaste nada antes do meu sim.

Depois do meu sim:
1. Baixe o kit numa pasta minha e rode os testes.
2. Me pergunte quais geradores eu tenho: Codex (assinatura), Agnes (chave grátis) ou Kie (créditos pagos). Use só os que eu tiver.
3. Me ajude a trocar o título, a cena e os estilos do prompts.json pelo meu caso.
4. Confira se os modelos e os preços do Kie ainda são os do gerar.py. Rode a simulação e me mostre a conta.
5. Só com outro sim meu, gere uma imagem por gerador. Se der certo, gere o resto e monte a página.
Nunca mostre as minhas chaves na tela.
```

## Quanto custa

O guia, as 70 imagens e o kit são grátis. Você só gasta se quiser repetir o teste: o Codex usa a cota do seu plano do ChatGPT, a Agnes não cobrou nada e o Kie cobra por imagem, em créditos comprados antes. As 50 imagens do Kie custaram US$ 0,42 em 29/12/2026. Confira o preço de hoje em https://kie.ai/pricing.

## O que vem no kit

Este kit serve para você escolher um gerador de imagem vendo o resultado, o tempo e o preço, sem adivinhar. Para isso, você recebe:

**A comparação pronta**

- **[Página da comparação](https://inematds.github.io/image-arena/)**: tabela e as 70 imagens, com clique para ampliar.
- **[Mosaico](mosaico.jpg)**: todas as imagens em um arquivo só, para mostrar a alguém.
- **[Medidas](medidas.jsonl)**: tempo, créditos e tamanho de cada imagem, para você conferir a nossa conta.

**Para fazer a sua**

- **[Lista de cena e estilos](prompts.json)**: é onde você troca a raposa pela sua ideia.
- **[Gerador](gerar.py)**: pede as imagens, mede tudo e mostra a conta antes.
- **[Montador](montar.py)**: transforma as medidas em página e mosaico.
- **[Testes](testes/test_arena.py) e [playbook](PLAYBOOK.md)**: conferem o kit sem gastar e ensinam a construir do zero.

---

## Instalação técnica

### Pré-requisitos

- Python 3.12 ou mais novo e a biblioteca Pillow (`pip install pillow`).
- Pelo menos um gerador: Codex CLI com login na assinatura (`codex login`), chave da Agnes ou chave do Kie.ai com créditos.
- Fonte DejaVu Sans Bold para os rótulos do mosaico (já vem na maioria dos Linux).
- Testado em Linux, com Python 3.12, em 29/12/2026.

### Baixar e configurar

```bash
git clone https://github.com/inematds/image-arena.git
cd image-arena
```

Crie um arquivo `.env` na pasta (ele já está no `.gitignore`) só com as chaves que você tem:

```bash
KIE_API_KEY=sua-chave
AGNES_API_KEY=sua-chave
```

As chaves também podem vir do ambiente ou do arquivo apontado por `IMAGE_ARENA_ENV`.

### Comandos

```bash
python3 -m unittest discover testes      # 13 testes, sem gerar nem gastar
python3 gerar.py --simular               # quantas imagens e quantos créditos
python3 gerar.py --teste                 # 1 imagem por gerador
python3 gerar.py                         # o resto; pula o que já está pronto
python3 gerar.py --motor codex,z-image   # só os que você escolher
python3 montar.py                        # index.html, mosaico.jpg e resumo.json (aceita --motor)
```

O `gerar.py` pula sozinho o gerador sem acesso (sem chave, ou sem o Codex instalado) e avisa. O Codex instalado entra por padrão e gasta a cota do seu plano: para deixá-lo de fora, use a mesma opção `--motor` na simulação, no teste, na geração e no `montar.py`.

Para usar a sua cena, troque `titulo`, `cena`, `cena_pt` e `estilos` em `prompts.json`. Cada medida guarda a marca do pedido que a gerou: com a cena nova, o programa gera tudo de novo e a página mostra só a sua rodada. Com a mesma cena, o que está pronto não é cobrado outra vez.

As notas da raposa somem quando a rodada muda. Para mostrar as suas, escreva em `notas.json` e use em `_rodada` o código que o `montar.py` imprime.

Os testes conferem também o exemplo da raposa: rode a suíte antes de trocar a cena.

### Arquivos

| Arquivo | O que é |
|---|---|
| `prompts.json` | o título da página, a cena e os estilos (o pedido vai em inglês) |
| `gerar.py` | pede as imagens, mede tempo e créditos, com trava de 130 créditos por rodada |
| `montar.py` | monta a página, o mosaico e o resumo |
| `notas.json` | a leitura visual de cada gerador e as observações; só aparece se `_rodada` for o código da rodada atual |
| `medidas.jsonl` | uma linha por imagem; vale a última de cada par gerador + estilo |
| `grande/`, `mini/` | cópias JPEG usadas pela página (os originais não vão para o repositório) |
| `guia/` | o guia em PT, EN e ES |

Em `medidas.jsonl`, o motor `codex` é uma primeira rodada, fora da comparação, porque o pedido citava um tamanho. As linhas `sonda*` são testes de formato do Codex. A rodada que vale é `codex-nativo`.

### Onde se troca o modelo

- **Kie:** o dicionário `KIE` em `gerar.py`, com o preço de cada um em `PRECO`.
- **Agnes:** fixo no código, na função `agnes`.
- **Codex:** a linha `model` do `~/.codex/config.toml`.

## O processo, do início ao fim

Quem faz: 🧠 você numa sessão com a IA · ⚙️ script · 🤖 `claude -p` (não usado neste kit).

| # | Passo | Comando | Quem |
|---|---|---|---|
| 1 | Escrever a cena e os estilos, em inglês (em português a Agnes costuma recusar) | editar `prompts.json` | 🧠 |
| 2 | Conferir modelos e preços do Kie | https://kie.ai/pricing → `KIE` e `PRECO` em `gerar.py` | 🧠 |
| 3 | Ver a conta | `python3 gerar.py --simular` | ⚙️ |
| 4 | Validar com 1 imagem por gerador | `python3 gerar.py --teste` | ⚙️ |
| 5 | Gerar o resto | `python3 gerar.py` | ⚙️ |
| 6 | Olhar as imagens e escrever a leitura | editar `notas.json` | 🧠 |
| 7 | Montar a página | `python3 montar.py` | ⚙️ |
| 8 | Publicar | `git push` → GitHub Pages (Actions) | ⚙️ |

**INEMA.CLUB** · https://inema.club
