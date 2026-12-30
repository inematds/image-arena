# Image Arena

[![Image Arena: ¿qué generador de imágenes va contigo?](guia/assets/banner-es.jpg)](https://inematds.github.io/image-arena/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Solo descubres si un generador de imágenes te sirve después de gastar tiempo o dinero en él. Image Arena muestra el mismo zorro pedido a **7 generadores**, en **10 estilos**, con el tiempo y el precio de cada uno. Es para quien crea imágenes con IA para publicaciones, clases o negocios y no sabe en qué generador gastar. Para comparar, basta con abrir la página. Para repetir la prueba con tu escena, necesitas Python y acceso a al menos uno de los generadores.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/image-arena/guia/es/** · Las 70 imágenes: **https://inematds.github.io/image-arena/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)**

[![Las 70 imágenes en un mosaico](mosaico.jpg)](https://inematds.github.io/image-arena/)

## El resultado del 29/12/2026

| Generador | Tiempo típico | Precio por imagen | Cuidado |
|---|---|---|---|
| Codex | 46,7 s | cuota de la suscripción | no respetó el formato 16:9 |
| Agnes | 12,8 s | US$ 0 | fondo de foto en el recorte de papel |
| Z-Image (Kie) | 8,6 s | US$ 0,0040 | calle demasiado clara |
| Muse Image 2.0 (Kie) | 37,1 s | US$ 0,0050 | agrega objetos |
| Flux 3 Klein (Kie) | 18,4 s | US$ 0,0080 | colores apagados |
| MiniMax H3 (Kie) | 5,5 s | US$ 0,0090 | a veces deforma |
| Seedream 5 Flash (Kie) | 18,1 s | US$ 0,0162 | el más caro de los cinco |

El tiempo típico es la mediana de 10 imágenes. Es una medición de un solo día, con una imagen por estilo. La columna "Cuidado" es la opinión de quien las miró, no una calificación.

## Pídeselo a tu IA

Abre Claude Code o Codex en una carpeta tuya y pega:

```text
Lee el repositorio https://github.com/inematds/image-arena (el README, el prompts.json y el gerar.py). Explícame en lenguaje sencillo qué compara y cuánto puede costar. No instales, no generes ni gastes nada antes de que yo diga que sí.

Después de mi sí:
1. Descarga el kit en una carpeta mía y ejecuta las pruebas.
2. Pregúntame qué generadores tengo: Codex (suscripción), Agnes (clave gratuita) o Kie (créditos pagados). Usa solo los que yo tenga.
3. Ayúdame a cambiar la escena y los estilos de prompts.json por mi caso. Guarda el medidas.jsonl del ejemplo con otro nombre.
4. Comprueba si los modelos y los precios de Kie siguen siendo los de gerar.py. Ejecuta la simulación y muéstrame la cuenta.
5. Solo con otro sí mío, genera una imagen por generador. Si sale bien, genera el resto y arma la página.
Nunca muestres mis claves en pantalla.
```

## Cuánto cuesta

La guía, las 70 imágenes y el kit son gratis. Solo gastas si quieres repetir la prueba: Codex usa la cuota de tu plan de ChatGPT, Agnes no cobró nada y Kie cobra por imagen, en créditos comprados por adelantado. Las 50 imágenes de Kie costaron US$ 0,42 el 29/12/2026. Consulta el precio de hoy en https://kie.ai/pricing.

## Qué incluye el kit

Este kit sirve para que elijas un generador de imágenes viendo el resultado, el tiempo y el precio, sin adivinar. Para eso, recibes:

**La comparación lista**

- **[Página de la comparación](https://inematds.github.io/image-arena/)**: tabla y las 70 imágenes, con clic para ampliar.
- **[Mosaico](mosaico.jpg)**: todas las imágenes en un solo archivo, para mostrárselo a alguien.
- **[Mediciones](medidas.jsonl)**: tiempo, créditos y tamaño de cada imagen, para que verifiques nuestra cuenta.

**Para hacer la tuya**

- **[Lista de escena y estilos](prompts.json)**: es donde cambias el zorro por tu idea.
- **[Generador](gerar.py)**: pide las imágenes, mide todo y muestra la cuenta antes.
- **[Armador](montar.py)**: convierte las mediciones en página y mosaico.
- **[Pruebas](testes/test_arena.py) y [playbook](PLAYBOOK.es.md)**: verifican el kit sin gastar y enseñan a construirlo desde cero.

---

## Instalación técnica

### Requisitos previos

- Python 3.10 o más reciente y la biblioteca Pillow (`pip install pillow`).
- Al menos un generador: Codex CLI con sesión iniciada en la suscripción (`codex login`), clave de Agnes o clave de Kie.ai con créditos.
- Fuente DejaVu Sans Bold para los rótulos del mosaico (ya viene en la mayoría de las distribuciones de Linux).
- Probado en Linux, el 29/12/2026.

### Descargar y configurar

```bash
git clone https://github.com/inematds/image-arena.git
cd image-arena
```

Crea un archivo `.env` en la carpeta (ya está en `.gitignore`) solo con las claves que tengas:

```bash
KIE_API_KEY=tu-clave
AGNES_API_KEY=tu-clave
```

Las claves también pueden venir del entorno o del archivo indicado por `IMAGE_ARENA_ENV`.

### Comandos

```bash
python3 -m unittest discover testes      # 7 pruebas, sin generar ni gastar
mv medidas.jsonl medidas-raposa.jsonl    # guarda el ejemplo y empieza desde cero
python3 gerar.py --simular               # cuántas imágenes y cuántos créditos
python3 gerar.py --teste                 # 1 imagen por generador
python3 gerar.py                         # el resto; omite lo que ya está listo
python3 gerar.py --motor z-image         # solo un generador
python3 montar.py                        # index.html, mosaico.jpg y resumo.json
```

La prueba `test_simular_nao_grava_nada` y la `test_pagina_tem_todas_as_imagens` verifican el ejemplo del zorro: ejecuta la batería de pruebas antes de cambiar la escena.

### Archivos

| Archivo | Qué es |
|---|---|
| `prompts.json` | la escena y los estilos, en inglés |
| `gerar.py` | pide las imágenes, mide tiempo y créditos, con un tope de 130 créditos por ejecución |
| `montar.py` | arma la página, el mosaico y el resumen |
| `notas.json` | la lectura visual de cada generador y las observaciones de la tabla |
| `medidas.jsonl` | una línea por imagen; vale la última de cada par generador + estilo |
| `grande/`, `mini/` | copias JPEG usadas por la página (los originales no van al repositorio) |
| `guia/` | la guía en PT, EN y ES |

En `medidas.jsonl`, el motor `codex` es una primera ejecución, fuera de la comparación, porque el pedido mencionaba un tamaño. Las líneas `sonda*` son pruebas de formato de Codex. La ejecución que vale es `codex-nativo`.

### Dónde se cambia el modelo

- **Kie:** el diccionario `KIE` en `gerar.py`, con el precio de cada uno en `PRECO`.
- **Agnes:** fijo en el código, en la función `agnes`.
- **Codex:** la línea `model` de `~/.codex/config.toml`.

## El proceso, de principio a fin

Quién lo hace: 🧠 tú en una sesión con la IA · ⚙️ script · 🤖 `claude -p` (no se usa en este kit).

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Escribir la escena y los estilos, en inglés (en portugués, Agnes suele rechazarlos) | editar `prompts.json` | 🧠 |
| 2 | Verificar modelos y precios de Kie | https://kie.ai/pricing → `KIE` y `PRECO` en `gerar.py` | 🧠 |
| 3 | Ver la cuenta | `python3 gerar.py --simular` | ⚙️ |
| 4 | Validar con 1 imagen por generador | `python3 gerar.py --teste` | ⚙️ |
| 5 | Generar el resto | `python3 gerar.py` | ⚙️ |
| 6 | Mirar las imágenes y escribir la lectura | editar `notas.json` | 🧠 |
| 7 | Armar la página | `python3 montar.py` | ⚙️ |
| 8 | Publicar | `git push` → GitHub Pages (Actions) | ⚙️ |

**INEMA.CLUB** · https://inema.club
