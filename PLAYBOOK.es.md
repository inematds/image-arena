# PLAYBOOK — Image Arena, de la carpeta vacía a la comparación publicada

Guía (qué es y por qué importa): https://inematds.github.io/image-arena/guia/es/ · Kit listo: https://github.com/inematds/image-arena

## 1. Lo que vas a construir

Una prueba que envía la **misma solicitud** a varios generadores de imágenes, mide el tiempo y el costo de cada uno y arma una página con tabla y mosaico.

```text
prompts.json ──> gerar.py ──> Codex (suscripción) ─┐
 escena + estilos          ├─> Agnes (API gratis) ─┼─> imagens/ + medidas.jsonl ──> montar.py ──> index.html + mosaico.jpg
                           └─> Kie (API de pago)  ─┘                 notas.json ──────┘
```

## 2. Antes de empezar

- Python 3.12 o más nuevo y Pillow (`pip install pillow`).
- Al menos un generador: Codex CLI con suscripción, clave de Agnes o clave de Kie con créditos.
- Costo: solo Kie cobra por imagen. El ejemplo completo costó 84,4 créditos (US$ 0,42) el 29/12/2026.

## 3. El árbol final

```text
image-arena/
├── prompts.json          # la escena y los estilos
├── gerar.py              # pide y mide
├── montar.py             # página y mosaico
├── notas.json            # tu lectura de las imágenes
├── medidas.jsonl         # una línea por imagen
├── testes/test_arena.py  # verifica sin gastar
└── .env                  # tus claves (nunca va a git)
```

## 4. Pasos

Quién lo hace: 🧠 tú · ⚙️ script · 🤖 Claude Code o Codex.

### Paso 1: crear la carpeta y proteger las claves (🧠)

```bash
mkdir -p image-arena/testes && cd image-arena && git init
printf 'imagens/\n.env\n__pycache__/\n*.log\n' > .gitignore
```

Verificación: `git check-ignore .env` → `.env`.

### Paso 2: escribir la escena y los estilos (🧠 con 🤖)

Solicitud para la IA:

```text
Crea prompts.json con "titulo" (el nombre de la comparación, p. ej.: "El mismo barco"), "cena_pt" (la escena en portugués, para la página), "cena" (un personaje, un lugar, la luz y el encuadre, en inglés, sin pedir texto en la imagen) y la lista "estilos", cada uno con id, nombre en portugués y la frase del estilo en inglés. El estilo habla solo de técnica, color y luz. Escena + estilo debe quedar por debajo de 1000 caracteres.
```

Verificación: `python3 -m json.tool prompts.json` muestra el archivo sin errores.

### Paso 3: escribir el generador (🤖 o copia)

```text
Crea gerar.py en Python, con urllib y Pillow. Para cada generador y cada estilo: arma "estilo + escena", pide UNA imagen 16:9, mide desde el envío hasta el archivo guardado y graba de inmediato una línea en medidas.jsonl, con una marca (hash) del texto de la solicitud. Solo omite lo que ya está listo si la marca es la misma y la imagen existe. Pon la marca en el nombre de los archivos, para que una escena no borre la otra. Codex: ejecuta "codex exec" en una carpeta temporal, sin OPENAI_API_KEY en el entorno, y copia el archivo original. Agnes y Kie: lee la clave del entorno o de .env y nunca la imprimas. Kie: createTask, consulta cada 1 segundo, descarga de inmediato y graba creditsConsumed. Desactiva la reescritura automática de la solicitud donde exista la opción. Un generador no espera al otro, pero dentro de cada uno va una imagen a la vez. Una falla entra en la tabla como falla, nunca se reemplaza con otro generador. Omite, con un aviso, el generador sin clave o sin Codex instalado. Opciones: --simular, --teste, --motor (acepta varios). Pon un tope de créditos por ronda.
```

Verificación: `python3 gerar.py --simular` muestra la cuenta y termina con `Nada foi gerado.` (no se generó nada).

### Paso 4: una imagen por generador (⚙️)

```bash
python3 gerar.py --teste
```

Para usar solo algunos, repite la misma opción en todos los comandos, incluido `montar.py`, por ejemplo `--motor codex,z-image`.

Verificación: una línea `ok` por generador. Abre las imágenes y mira el tamaño: un generador puede ignorar el 16:9.

### Paso 5: el resto (⚙️)

```bash
python3 gerar.py
```

Verificación: `grep -c '"ok": true' medidas.jsonl` → generadores × estilos. Si una solicitud falló, ejecútalo de nuevo: lo que está listo no se repite.

### Paso 6: mirar y escribir (🧠)

Abre las imágenes de un estilo a la vez, en tamaño grande, y escribe en `notas.json` una frase por generador: qué acertó y qué falló. Ejecuta `montar.py` una vez y copia en `_rodada` el código que imprime: sin eso, la página oculta las notas, para no mezclarlas con las de otra prueba. Es una opinión, y la página lo dice.

### Paso 7: armar la página (🤖 o copia, después ⚙️)

```text
Crea montar.py: lee medidas.jsonl (solo las líneas con la marca de la escena actual; vale la última de cada generador + estilo), calcula la mediana, el mínimo y el máximo del tiempo y el costo real, muestra la espera total cuando hubo una segunda solicitud, haz copias JPEG grandes y pequeñas, y arma index.html con la tabla, las imágenes agrupadas por estilo y clic para ampliar. Muestra cada imagen completa, sin recortar ni estirar. Haz también mosaico.jpg.
```

```bash
python3 montar.py
```

Verificación: abre `index.html` en la computadora y en el celular.

## 5. Errores que ya cometimos por ti

| Lo que pasó | Qué hacer |
|---|---|
| Le pedimos un tamaño exacto a Codex y la imagen volvió alterada | pide el archivo original y mide lo que llegó |
| El mosaico estiró las imágenes de otro formato | ajústalas con margen, sin estirar |
| La primera imagen de dos generadores tardó de 41 a 61 s y las demás, de 5 a 18 s | usa la mediana y muestra también el mínimo y el máximo |
| El tiempo ocultaba la espera de la solicitud que falló | muestra también el total con la repetición |
| El tope de créditos sumaba rondas anteriores | cuenta solo la ronda actual |

## 6. Repetir cuando cambie

El precio, la cola y los modelos cambian rápido. Para repetir, revisa la tabla de Kie, actualiza `KIE` y `PRECO` en `gerar.py` y vuelve al paso 4 con la opción `--refazer`, que genera de nuevo la misma escena.
