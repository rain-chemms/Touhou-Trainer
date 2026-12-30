# Touhou Trainer

Un entrenador de escritorio para Windows destinado a los 13 juegos principales de
Touhou Project. Lee y modifica la memoria del juego en tiempo real y ofrece
multiplicadores opcionales de daño, velocidad de movimiento y cadencia de tiro
durante la ejecución. No modifica los archivos del juego ni contiene datos del
juego.

![Interface screenshot](../images/screenshots/screenshot.es.png)

## Juegos compatibles

| ID | Título oficial en inglés |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## Funcionalidades

- Leer, definir y bloquear el Poder, las Vidas y las Cartas de hechizo (bombas)
  actuales y, cuando el juego lo permite, la Puntuación actual.
- Multiplicador de daño en tiempo de ejecución (0.10–100.00×), multiplicador de
  velocidad de movimiento del jugador (0.10–10.00×) y multiplicador de cadencia
  de tiro que se aplica tanto al disparo principal como a las opciones
  (0.10–10.00×).
- Los parches se aplican solo al proceso en ejecución y se restauran al
  desactivar el multiplicador o cerrar el entrenador.
- Validación automática de la versión del ejecutable del juego seleccionado.
- 18 idiomas de interfaz y una lista de idiomas desplazable.
- Reconocimiento de DPI del sistema con escalado automático de las fuentes de Tk.

## Idiomas de la interfaz

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Consulta el [índice de idiomas](README.md) para ver los enlaces a todos los
README localizados.

## Requisitos

- Windows 10 u 11, de 64 bits.
- Python 3.10 o posterior (se recomienda Python 3.12) con `tkinter` de la
  biblioteca estándar.
- PyInstaller solo es necesario para compilar el ejecutable portable. Si no está
  instalado, el script de compilación lo instala en un entorno virtual temporal.
- El ejecutable correspondiente a una versión compatible del juego ya debe estar
  en ejecución.

## Ejecutar desde el código fuente

Ejecuta desde la raíz del proyecto:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` acepta los ID enumerados arriba. `--lang` acepta los códigos de idioma
de la interfaz usados por los archivos de idioma (por ejemplo, `en`, `de`,
`pt-BR`, `zh-Hans`). El entrenador también se puede iniciar con `START.bat`.

## Compilar la versión portable

Ejecuta desde la raíz del proyecto:

```powershell
python th20_trainer\build_release.py
```

El script valida todos los archivos de idioma, compila el ejecutable de un solo
archivo con PyInstaller, actualiza el SHA-256 en `release/使用说明.txt` y crea
`release/TouhouTrainer-portable-win64.zip`. Los archivos JSON localizados se
incorporan al ejecutable. `release/使用说明.txt` debe existir; está incluido en
este árbol de código fuente, mientras que el exe y el zip generados no se
versionan intencionalmente.

## Estructura del proyecto

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, backends de memoria y parches en tiempo de ejecución
│  ├─ i18n.py               # carga de idiomas, alias y respaldo
│  ├─ build_release.py      # compilación de la versión portable
│  ├─ README.md             # manual técnico completo (en chino)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 catálogos JSON
├─ release/使用说明.txt      # manual del usuario final y archivo de marcador/actualización de hash
├─ docs/
│  ├─ AI_HANDOFF.md         # notas detalladas de continuación para agentes de IA
│  ├─ images/
│  └─ i18n/                 # archivos README localizados
├─ AGENTS.md                # reglas breves de entrada para agentes de IA
├─ README.md                # entrada principal del proyecto
└─ .gitignore
```

## Documentación

- [Manual técnico completo (en chino)](../../th20_trainer/README.md)
- [Notas de continuación para agentes de IA](../AI_HANDOFF.md)
- [Índice de idiomas](README.md)
- [Entrada principal del proyecto](../../README.md)

## Notas y limitaciones

- Usa el entrenador solo con juegos que poseas legalmente. Los ejecutables,
  archivos de datos y recursos del juego no se incluyen en este repositorio.
- El entrenador solo modifica la memoria del proceso. Cerrar el entrenador o
  reiniciar el juego restaura los valores y bytes de código originales.
- Algunas entradas comparten un mutex de instancia única (TH12, TH13 y TH14);
  ejecuta solo una de ellas a la vez.
- Si se cambia el escalado de pantalla de Windows mientras el entrenador ya está
  en ejecución, la ventana puede verse temporalmente borrosa hasta que se
  reinicie el entrenador. Los cambios de escalado en configuraciones de varios
  monitores no se gestionan mediante Per-Monitor V2 en esta versión.
- El texto en árabe está totalmente traducido y se muestra en pantalla, pero la
  disposición general de la interfaz sigue siendo de izquierda a derecha.
