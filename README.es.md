# Image Arena

[![Image Arena: ¿qué generador de imágenes va contigo?](guia/assets/banner-es.jpg)](https://inematds.github.io/image-arena/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Solo descubres si un generador de imágenes te sirve después de gastar tiempo o dinero en él. Image Arena muestra el mismo zorro pedido a **7 generadores**, en **10 estilos**, con el tiempo y el precio de cada uno. Es para quienes crean imágenes con IA para publicaciones, clases o negocios y no saben en qué generador gastar. Para comparar, basta con abrir la página. Para repetir la prueba con tu propia escena, necesitas Python y acceso a por lo menos uno de los generadores.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/image-arena/guia/es/** · Las 70 imágenes: **https://inematds.github.io/image-arena/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)**

[![Las 70 imágenes en un mosaico](mosaico.jpg)](https://inematds.github.io/image-arena/)

## El resultado del 29/12/2026

| Generador | Tiempo del pedido que funcionó | Precio por imagen | Cuidado |
|---|---|---|---|
| Codex | 46,7 s | límite de uso de la suscripción | no respetó el formato 16:9 (pantalla ancha) |
| Agnes | 12,8 s | US$ 0 | fondo fotográfico en el recorte de papel |
| Z-Image (Kie) | 8,6 s | US$ 0,0040 | calle demasiado clara |
| Muse Image 2.0 (Kie) | 37,1 s | US$ 0,0050 | agrega objetos |
| Flux 3 Klein (Kie) | 18,4 s | US$ 0,0080 | colores apagados |
| MiniMax H3 (Kie) | 5,5 s | US$ 0,0090 | a veces deforma |
| Seedream 5 Flash (Kie) | 18,1 s | US$ 0,0162 | el más caro de los cinco |

El tiempo es la mediana de 10 imágenes, desde el pedido que funcionó hasta el archivo guardado. Dos imágenes necesitaron un segundo pedido y la espera total fue mayor: 95,2 s en el anime de Muse y 45,2 s en la animación 3D de Seedream. Los cinco de Kie son los más baratos para pedir una imagen a la vez. Es una medición de un solo día, con una imagen por estilo. La columna "Cuidado" es la opinión de quien las miró, no una calificación.

## Pídeselo a tu IA

Abre Claude Code o Codex en una carpeta tuya y pega:

```text
Lee el repositorio https://github.com/inematds/image-arena (el README, el prompts.json y el gerar.py). Explícame en lenguaje sencillo qué compara y cuánto puede costar. No instales, no generes ni gastes nada antes de que yo diga que sí.

Después de mi sí:
1. Descarga el kit en una carpeta mía y ejecuta las pruebas.
2. Pregúntame qué generadores tengo: Codex (suscripción), Agnes (clave gratis) o Kie (créditos pagados). Usa solo los que yo tenga.
3. Ayúdame a cambiar el título, la escena y los estilos del prompts.json según mi caso.
4. Verifica si los modelos y los precios de Kie siguen siendo los del gerar.py. Ejecuta la simulación y muéstrame la cuenta.
5. Solo con otro sí mío, genera una imagen por generador. Si funciona, genera el resto y arma la página.
Nunca muestres mis claves en la pantalla.
```

## Cuánto cuesta

La guía, las 70 imágenes y el kit son gratis. Solo gastas si quieres repetir la prueba: Codex usa la cuota de tu plan de ChatGPT, Agnes no cobró nada y Kie cobra por imagen, en créditos comprados por adelantado. Las 50 imágenes de Kie costaron US$ 0,42 el 29/12/2026. Consulta el precio de hoy en https://kie.ai/pricing.

## Qué incluye el kit

Este kit te sirve para elegir un generador de imágenes viendo el resultado, el tiempo y el precio, sin adivinar. Para eso, recibes:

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

- Python 3.12 o más reciente y la biblioteca Pillow (`pip install pillow`).
- Por lo menos un generador: Codex CLI con sesión iniciada en la suscripción (`codex login`), clave de Agnes o clave de Kie.ai con créditos.
- Fuente DejaVu Sans Bold para las etiquetas del mosaico (ya viene en la mayoría de las distribuciones de Linux).
- Probado en Linux, con Python 3.12, el 29/12/2026.

### Descargar y configurar

```bash
git clone https://github.com/inematds/image-arena.git
cd image-arena
```

Crea un archivo `.env` en la carpeta (ya está en el `.gitignore`) solo con las claves que tengas:

```bash
KIE_API_KEY=tu-clave
AGNES_API_KEY=tu-clave
```

Las claves también pueden venir del entorno o del archivo indicado por `IMAGE_ARENA_ENV`.

### Comandos

```bash
python3 -m unittest discover testes      # 13 pruebas, sin generar ni gastar
python3 gerar.py --simular               # cuántas imágenes y cuántos créditos
python3 gerar.py --teste                 # 1 imagen por generador
python3 gerar.py                         # el resto; omite lo que ya está listo
python3 gerar.py --motor codex,z-image   # solo los que elijas
python3 montar.py                        # index.html, mosaico.jpg y resumo.json (acepta --motor)
```

El `gerar.py` omite por sí solo el generador sin acceso (sin clave, o sin Codex instalado) y avisa. Si Codex está instalado, se incluye de forma predeterminada y gasta la cuota de tu plan: para dejarlo fuera, usa la misma opción `--motor` en la simulación, en la prueba, en la generación y en el `montar.py`.

Para usar tu escena, cambia `titulo`, `cena`, `cena_pt` y `estilos` en `prompts.json`. Cada medición guarda la marca del pedido que la generó: con la escena nueva, el programa genera todo de nuevo y la página muestra solo tu ronda. Con la misma escena, lo que está listo no se cobra otra vez.

Las notas del zorro desaparecen cuando cambia la ronda. Para mostrar las tuyas, escríbelas en `notas.json` y usa en `_rodada` el código que imprime el `montar.py`.

Las pruebas también verifican el ejemplo del zorro: ejecuta la batería antes de cambiar la escena.

### Archivos

| Archivo | Qué es |
|---|---|
| `prompts.json` | el título de la página, la escena y los estilos (el pedido va en inglés) |
| `gerar.py` | pide las imágenes, mide tiempo y créditos, con un tope de 130 créditos por ronda |
| `montar.py` | arma la página, el mosaico y el resumen |
| `notas.json` | la lectura visual de cada generador y las observaciones; solo aparece si `_rodada` es el código de la ronda actual |
| `medidas.jsonl` | una línea por imagen; vale la última de cada par generador + estilo |
| `grande/`, `mini/` | copias JPEG usadas por la página (los originales no van al repositorio) |
| `guia/` | la guía en PT, EN y ES |

En `medidas.jsonl`, el motor `codex` es una primera ronda, fuera de la comparación, porque el pedido mencionaba un tamaño. Las líneas `sonda*` son pruebas de formato de Codex. La ronda que vale es `codex-nativo`.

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
