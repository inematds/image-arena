# PLAYBOOK — Image Arena, da pasta vazia à comparação publicada

Guia (o que é e por que importa): https://inematds.github.io/image-arena/guia/ · Kit pronto: https://github.com/inematds/image-arena

## 1. O que você vai construir

Um teste que manda o **mesmo pedido** a vários geradores de imagem, mede tempo e custo de cada um e monta uma página com tabela e mosaico.

```text
prompts.json ──> gerar.py ──> Codex (assinatura)  ─┐
 cena + estilos            ├─> Agnes (API grátis) ─┼─> imagens/ + medidas.jsonl ──> montar.py ──> index.html + mosaico.jpg
                           └─> Kie (API paga)     ─┘                 notas.json ──────┘
```

## 2. Antes de começar

- Python 3.12 ou mais novo e Pillow (`pip install pillow`).
- Pelo menos um gerador: Codex CLI com assinatura, chave da Agnes ou chave do Kie com créditos.
- Custo: só o Kie cobra por imagem. O exemplo inteiro custou 84,4 créditos (US$ 0,42) em 29/12/2026.

## 3. A árvore final

```text
image-arena/
├── prompts.json          # a cena e os estilos
├── gerar.py              # pede e mede
├── montar.py             # página e mosaico
├── notas.json            # a sua leitura das imagens
├── medidas.jsonl         # uma linha por imagem
├── testes/test_arena.py  # confere sem gastar
└── .env                  # as suas chaves (nunca vai para o git)
```

## 4. Passos

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code ou Codex.

### Passo 1: criar a pasta e proteger as chaves (🧠)

```bash
mkdir -p image-arena/testes && cd image-arena && git init
printf 'imagens/\n.env\n__pycache__/\n*.log\n' > .gitignore
```

Conferência: `git check-ignore .env` → `.env`.

### Passo 2: escrever a cena e os estilos (🧠 com 🤖)

Pedido para a IA:

```text
Crie prompts.json com "titulo" (o nome da comparação, ex.: "O mesmo barco"), "cena_pt" (a cena em português, para a página), "cena" (um personagem, um lugar, a luz e o enquadramento, em inglês, sem pedir texto na imagem) e a lista "estilos", cada um com id, nome em português e a frase do estilo em inglês. O estilo fala só de técnica, cor e luz. Cena + estilo tem de ficar abaixo de 1000 caracteres.
```

Conferência: `python3 -m json.tool prompts.json` mostra o arquivo sem erro.

### Passo 3: escrever o gerador (🤖 ou cópia)

```text
Crie gerar.py em Python, com urllib e Pillow. Para cada gerador e cada estilo: monte "estilo + cena", peça UMA imagem 16:9, meça do envio até o arquivo salvo e grave uma linha em medidas.jsonl na hora, com uma marca (hash) do texto do pedido. Só pule o que já está pronto se a marca for a mesma e a imagem existir. Ponha a marca no nome dos arquivos, para uma cena não apagar a outra. Codex: rode "codex exec" numa pasta temporária, sem OPENAI_API_KEY no ambiente, e copie o arquivo original. Agnes e Kie: leia a chave do ambiente ou do .env e nunca a imprima. Kie: createTask, consulta a cada 1 segundo, baixe na hora e grave creditsConsumed. Desligue a reescrita automática do pedido onde houver a opção. Um gerador não espera o outro, mas dentro de cada um vai uma imagem por vez. Falha entra na tabela como falha, nunca trocada por outro gerador. Pule, com aviso, o gerador sem chave ou sem o Codex instalado. Opções: --simular, --teste, --motor (aceita vários). Ponha um teto de créditos por rodada.
```

Conferência: `python3 gerar.py --simular` mostra a conta e termina com `Nada foi gerado.`

### Passo 4: uma imagem por gerador (⚙️)

```bash
python3 gerar.py --teste
```

Para usar só alguns, repita a mesma opção em todos os comandos, inclusive no `montar.py`, por exemplo `--motor codex,z-image`.

Conferência: uma linha `ok` por gerador. Abra as imagens e olhe o tamanho: um gerador pode ignorar o 16:9.

### Passo 5: o resto (⚙️)

```bash
python3 gerar.py
```

Conferência: `grep -c '"ok": true' medidas.jsonl` → geradores × estilos. Se um pedido falhou, rode de novo: o que está pronto não se repete.

### Passo 6: olhar e escrever (🧠)

Abra as imagens de um estilo por vez, em tamanho grande, e escreva em `notas.json` uma frase por gerador: o que acertou e o que errou. Rode o `montar.py` uma vez e copie para `_rodada` o código que ele imprime: sem isso, a página esconde as notas, para não misturar com as de outro teste. É opinião, e a página diz isso.

### Passo 7: montar a página (🤖 ou cópia, depois ⚙️)

```text
Crie montar.py: leia medidas.jsonl (só as linhas com a marca da cena atual; vale a última de cada gerador + estilo), calcule mediana, mínimo e máximo do tempo e o custo real, mostre a espera total quando houve um segundo pedido, faça cópias JPEG grandes e pequenas, e monte index.html com a tabela, as imagens agrupadas por estilo e clique para ampliar. Mostre cada imagem inteira, sem cortar nem esticar. Faça também mosaico.jpg.
```

```bash
python3 montar.py
```

Conferência: abra o `index.html` no computador e no celular.

## 5. Erros que já cometemos por você

| O que aconteceu | O que fazer |
|---|---|
| Pedimos um tamanho exato ao Codex e a imagem voltou alterada | peça o arquivo original e meça o que veio |
| O mosaico esticou as imagens de outro formato | encaixe com margem, sem esticar |
| A primeira imagem de dois geradores levou de 41 a 61 s e as outras, de 5 a 18 s | use a mediana e mostre também o mínimo e o máximo |
| O tempo escondia a espera do pedido que falhou | mostre também o total com a repetição |
| O teto de créditos somava rodadas antigas | conte só a rodada atual |

## 6. Repetir quando mudar

Preço, fila e modelos mudam rápido. Para repetir, confira a tabela do Kie, atualize `KIE` e `PRECO` em `gerar.py` e volte ao passo 4 com a opção `--refazer`, que gera de novo a mesma cena.
