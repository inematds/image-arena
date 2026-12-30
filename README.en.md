# Image Arena

[![Image Arena: which image generator suits you?](guia/assets/banner-en.jpg)](https://inematds.github.io/image-arena/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

You only find out whether an image generator works for you after spending time or money on it. Image Arena shows the same fox requested from **7 generators**, in **10 styles**, with the time and price for each one. It is for people who create AI images for posts, classes or business and don't know which generator to spend on. To compare them, just open the page. To repeat the test with your own scene, you need Python and access to at least one of the generators.

## 📖 User guide

Full guide: **https://inematds.github.io/image-arena/guia/en/** · All 70 images: **https://inematds.github.io/image-arena/** · Build it from scratch: **[PLAYBOOK.en.md](PLAYBOOK.en.md)**

[![The 70 images in a mosaic](mosaico.jpg)](https://inematds.github.io/image-arena/)

## Results from December 29, 2026

| Generator | Typical time | Price per image | Watch out for |
|---|---|---|---|
| Codex | 46.7 s | subscription quota | did not follow the 16:9 format |
| Agnes | 12.8 s | US$0 | photo background in the paper cutout |
| Z-Image (Kie) | 8.6 s | US$0.0040 | street too bright |
| Muse Image 2.0 (Kie) | 37.1 s | US$0.0050 | adds objects |
| Flux 3 Klein (Kie) | 18.4 s | US$0.0080 | washed-out colors |
| MiniMax H3 (Kie) | 5.5 s | US$0.0090 | sometimes distorts |
| Seedream 5 Flash (Kie) | 18.1 s | US$0.0162 | the most expensive of the five |

Typical time is the median of 10 images. This is a single day's measurement, with one image per style. The "Watch out for" column is the opinion of the person who looked at the images, not a score.

## Ask your AI

Open Claude Code or Codex in a folder of your own and paste:

```text
Read the repository https://github.com/inematds/image-arena (the README, prompts.json and gerar.py). Explain to me in plain language what it compares and how much it may cost. Do not install, generate or spend anything before I say yes.

After I say yes:
1. Download the kit into a folder of mine and run the tests.
2. Ask me which generators I have: Codex (subscription), Agnes (free key) or Kie (paid credits). Use only the ones I have.
3. Help me change the scene and styles in prompts.json to fit my case. Save the example medidas.jsonl under another name.
4. Check whether the Kie models and prices are still the ones in gerar.py. Run the simulation and show me the cost.
5. Only after another yes from me, generate one image per generator. If that works, generate the rest and build the page.
Never show my keys on screen.
```

## How much it costs

The guide, the 70 images and the kit are free. You only spend money if you want to repeat the test: Codex uses your ChatGPT plan quota, Agnes charged nothing and Kie charges per image, in credits bought in advance. The 50 Kie images cost US$0.42 on December 29, 2026. Check today's price at https://kie.ai/pricing.

## What's in the kit

This kit helps you choose an image generator by seeing the result, the time and the price, with no guesswork. For that, you get:

**The ready-made comparison**

- **[Comparison page](https://inematds.github.io/image-arena/)**: a table and the 70 images, click to enlarge.
- **[Mosaic](mosaico.jpg)**: all the images in a single file, to show someone.
- **[Measurements](medidas.jsonl)**: time, credits and size of each image, so you can check our math.

**To make your own**

- **[Scene and style list](prompts.json)**: this is where you swap the fox for your idea.
- **[Generator](gerar.py)**: requests the images, measures everything and shows the cost beforehand.
- **[Builder](montar.py)**: turns the measurements into a page and a mosaic.
- **[Tests](testes/test_arena.py) and [playbook](PLAYBOOK.en.md)**: check the kit without spending anything and teach you to build it from scratch.

---

## Technical installation

### Prerequisites

- Python 3.10 or newer and the Pillow library (`pip install pillow`).
- At least one generator: Codex CLI logged in with a subscription (`codex login`), an Agnes key or a Kie.ai key with credits.
- DejaVu Sans Bold font for the mosaic labels (already included in most Linux distributions).
- Tested on Linux, on December 29, 2026.

### Download and configure

```bash
git clone https://github.com/inematds/image-arena.git
cd image-arena
```

Create a `.env` file in the folder (it is already in `.gitignore`) with only the keys you have:

```bash
KIE_API_KEY=sua-chave
AGNES_API_KEY=sua-chave
```

The keys can also come from the environment or from the file pointed to by `IMAGE_ARENA_ENV`.

### Commands

```bash
python3 -m unittest discover testes      # 7 tests, without generating or spending
mv medidas.jsonl medidas-raposa.jsonl    # saves the example and starts from scratch
python3 gerar.py --simular               # how many images and how many credits
python3 gerar.py --teste                 # 1 image per generator
python3 gerar.py                         # the rest; skips what is already done
python3 gerar.py --motor z-image         # only one generator
python3 montar.py                        # index.html, mosaico.jpg and resumo.json
```

The `test_simular_nao_grava_nada` and `test_pagina_tem_todas_as_imagens` tests check the fox example: run the suite before changing the scene.

### Files

| File | What it is |
|---|---|
| `prompts.json` | the scene and styles, in English |
| `gerar.py` | requests the images, measures time and credits, with a cap of 130 credits per run |
| `montar.py` | builds the page, the mosaic and the summary |
| `notas.json` | the visual assessment of each generator and the table remarks |
| `medidas.jsonl` | one line per image; the last one for each generator + style pair counts |
| `grande/`, `mini/` | JPEG copies used by the page (the originals are not committed to the repository) |
| `guia/` | the guide in PT, EN and ES |

In `medidas.jsonl`, the `codex` engine is a first run, left out of the comparison, because the request mentioned a size. The `sonda*` lines are Codex format tests. The run that counts is `codex-nativo`.

### Where to change the model

- **Kie:** the `KIE` dictionary in `gerar.py`, with the price of each one in `PRECO`.
- **Agnes:** hardcoded, in the `agnes` function.
- **Codex:** the `model` line in `~/.codex/config.toml`.

## The process, from start to finish

Who does it: 🧠 you in a session with the AI · ⚙️ script · 🤖 `claude -p` (not used in this kit).

| # | Step | Command | Who |
|---|---|---|---|
| 1 | Write the scene and styles, in English (in Portuguese, Agnes tends to refuse) | edit `prompts.json` | 🧠 |
| 2 | Check Kie models and prices | https://kie.ai/pricing → `KIE` and `PRECO` in `gerar.py` | 🧠 |
| 3 | See the cost | `python3 gerar.py --simular` | ⚙️ |
| 4 | Validate with 1 image per generator | `python3 gerar.py --teste` | ⚙️ |
| 5 | Generate the rest | `python3 gerar.py` | ⚙️ |
| 6 | Look at the images and write the assessment | edit `notas.json` | 🧠 |
| 7 | Build the page | `python3 montar.py` | ⚙️ |
| 8 | Publish | `git push` → GitHub Pages (Actions) | ⚙️ |

**INEMA.CLUB** · https://inema.club
