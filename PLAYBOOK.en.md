# PLAYBOOK — Image Arena, from empty folder to published comparison

Guide (what it is and why it matters): https://inematds.github.io/image-arena/guia/en/ · Ready-made kit: https://github.com/inematds/image-arena

## 1. What you will build

A test that sends the **same request** to several image generators, measures each one's time and cost, and builds a page with a table and a mosaic.

```text
prompts.json ──> gerar.py ──> Codex (subscription) ─┐
 scene + styles            ├─> Agnes (free API)    ─┼─> imagens/ + medidas.jsonl ──> montar.py ──> index.html + mosaico.jpg
                           └─> Kie (paid API)      ─┘                 notas.json ──────┘
```

## 2. Before you start

- Python 3.12 or newer and Pillow (`pip install pillow`).
- At least one generator: Codex CLI with a subscription, an Agnes key, or a Kie key with credits.
- Cost: only Kie charges per image. The whole example cost 84.4 credits (US$0.42) on December 29, 2026.

## 3. The final tree

```text
image-arena/
├── prompts.json          # the scene and the styles
├── gerar.py              # requests and measures
├── montar.py             # page and mosaic
├── notas.json            # your reading of the images
├── medidas.jsonl         # one line per image
├── testes/test_arena.py  # checks without spending
└── .env                  # your keys (never goes into git)
```

## 4. Steps

Who does it: 🧠 you · ⚙️ script · 🤖 Claude Code or Codex.

### Step 1: create the folder and protect your keys (🧠)

```bash
mkdir -p image-arena/testes && cd image-arena && git init
printf 'imagens/\n.env\n__pycache__/\n*.log\n' > .gitignore
```

Check: `git check-ignore .env` → `.env`.

### Step 2: write the scene and the styles (🧠 with 🤖)

Request for the AI:

```text
Create prompts.json with "titulo" (the name of the comparison, e.g.: "The same boat"), "cena_pt" (the scene in Portuguese, for the page), "cena" (a character, a place, the light and the framing, in English, without asking for text in the image) and the list "estilos", each with an id, a name in Portuguese and the style sentence in English. The style talks only about technique, color and light. Scene + style must stay under 1000 characters.
```

Check: `python3 -m json.tool prompts.json` shows the file without errors.

### Step 3: write the generator (🤖 or copy)

```text
Create gerar.py in Python, with urllib and Pillow. For each generator and each style: build "style + scene", request ONE 16:9 image, measure from sending to the saved file and write a line to medidas.jsonl right away, with a mark (hash) of the request text. Only skip what is already done if the mark is the same and the image exists. Put the mark in the file names, so that one scene does not erase another. Codex: run "codex exec" in a temporary folder, without OPENAI_API_KEY in the environment, and copy the original file. Agnes and Kie: read the key from the environment or from .env and never print it. Kie: createTask, poll every 1 second, download right away and record creditsConsumed. Turn off automatic prompt rewriting wherever that option exists. One generator does not wait for another, but within each one it is one image at a time. A failure goes into the table as a failure, never replaced by another generator. Skip, with a warning, any generator without a key or without Codex installed. Options: --simular, --teste, --motor (accepts several). Set a credit cap per run.
```

Check: `python3 gerar.py --simular` shows the estimate and ends with `Nada foi gerado.` (meaning "Nothing was generated.").

### Step 4: one image per generator (⚙️)

```bash
python3 gerar.py --teste
```

To use only some of them, repeat the same option in every command, including `montar.py`, for example `--motor codex,z-image`.

Check: one `ok` line per generator. Open the images and look at the size: a generator may ignore the 16:9.

### Step 5: the rest (⚙️)

```bash
python3 gerar.py
```

Check: `grep -c '"ok": true' medidas.jsonl` → generators × styles. If a request failed, run it again: what is already done is not repeated.

### Step 6: look and write (🧠)

Open the images one style at a time, at full size, and write in `notas.json` one sentence per generator: what it got right and what it got wrong. Run `montar.py` once and copy the code it prints into `_rodada`: without it, the page hides the notes, so they don't get mixed up with those from another test. It is opinion, and the page says so.

### Step 7: build the page (🤖 or copy, then ⚙️)

```text
Create montar.py: read medidas.jsonl (only the lines with the current scene's mark; the last one for each generator + style counts), calculate the median, minimum and maximum time and the actual cost, show the total wait when there was a second request, make large and small JPEG copies, and build index.html with the table, the images grouped by style and click to enlarge. Show each image whole, without cropping or stretching. Also make mosaico.jpg.
```

```bash
python3 montar.py
```

Check: open `index.html` on your computer and on your phone.

## 5. Mistakes we already made for you

| What happened | What to do |
|---|---|
| We asked Codex for an exact size and the image came back altered | ask for the original file and measure what came back |
| The mosaic stretched images that had a different aspect ratio | fit them with a margin, without stretching |
| The first image from two generators took 41 to 61 s and the others, 5 to 18 s | use the median and also show the minimum and maximum |
| The time hid the wait for the request that failed | also show the total including the retry |
| The credit cap added up old runs | count only the current run |

## 6. Repeat when things change

Prices, queues and models change fast. To repeat the test, check Kie's price table, update `KIE` and `PRECO` in `gerar.py` and go back to step 4 with the `--refazer` option, which generates the same scene again.
