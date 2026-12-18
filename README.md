# SFC Voice Commander

![SFC Voice Commander](images/image.png)

Control por voz de **Star Trek: Starfleet Command Gold Edition** (Windows). Le hablás a la
tripulación como capitán ("Korak, fuego al siguiente", "computadora, preparar combate") y el
sistema convierte la orden en pulsaciones de teclado reales sobre el juego.

Hoy el foco es el **skirmish**: pelea mano a mano, nave contra nave. Por eso los comandos más
trabajados son los de ataque, que encadenan varias teclas en una sola orden.

Documentos del proyecto:

| Documento | Para qué |
|---|---|
| `docs/manual_comandos.md` | Manual para jugar: cada comando, su oficial, sus teclas y todas sus frases. Se genera con `scripts/generar_manual.py`, no se edita a mano |
| `PRUEBAS.md` | Checklist de lo que hay que probar en la Windows, con lugar para anotar resultados |
| `ROADMAP.md` | Bitácora detallada: qué se probó, qué funcionó y qué se decidió, por fecha |
| `docs/feedback_sesiones.md` | Resumen de las sesiones de feedback con Pato |
| `docs/hotkeys_sfc2.md` | Teclas del juego, extraídas de los manuales oficiales |
| `WISHLIST.md` | Ideas a futuro, todavía no comprometidas |

## Cómo funciona

```
micrófono ──▶ compuerta local (Vosk, sin red)
                 │  solo si escucha el nombre de un oficial
                 ▼
          sesión Realtime de OpenAI (gpt-realtime-2.1)
          un agente por oficial, cada comando es una tool
                 │  tool call
                 ▼
          fase1.ejecutar_accion ──▶ pydirectinput (SendInput) ──▶ juego
                 │
                 ▼
          respuesta del oficial: voz + panel web con su retrato
```

1. **El micrófono está siempre abierto, pero no se manda todo.** Una compuerta local con Vosk
   escucha sin red y abre solo cuando oye el nombre de un oficial ("computadora", "Korak",
   "T'Lara"…). Así no se paga audio de fondo.
2. **El modelo de voz decide el comando.** El audio va a una sesión Realtime de OpenAI armada con
   el **Agents SDK**. Cada oficial es un agente; cada comando, una tool. El prompt lleva todas las
   frases típicas de cada comando y reglas para palabras ambiguas ("máquina" a secas → pregunta
   qué velocidad). Nombrar a un oficial es un *handoff* a su agente.
3. **En paralelo se transcribe** con `gpt-4o-mini-transcribe`, solo para mostrar y registrar qué
   se dijo. La decisión la toma el modelo de voz, no la transcripción.
4. **Las teclas las aprieta Python.** `pydirectinput` usa `SendInput` de Win32, que es lo que un
   juego DirectX viejo acepta. Hace falta correr la consola **como Administrador** (si no, Windows
   bloquea el input por UIPI).
5. **El oficial contesta** con una frase grabada ("armas listas") y el panel web muestra su
   retrato y el comando ejecutado.

### Comandos y combos

- **Comandos simples:** una frase, una tecla o atajo (alerta roja, disparar, siguiente enemigo,
  velocidad…).
- **Combos:** una frase, varias teclas en secuencia. Por ejemplo, "a la carga" hace alerta roja,
  sobrecarga de armas, selecciona un enemigo, lo sigue a toda máquina y deja el fuego continuo.
  Todos los combos de ataque arrancan poniendo las armas en sobrecarga.
- **Fuego continuo:** algunos combos dejan disparando `Z` cada 2 s, 10 veces, en segundo plano.
  "Alto el fuego" lo corta.
- **Cadenas:** "alerta roja y media máquina" ejecuta las dos órdenes en orden.

Todo sale de un solo lugar: los diccionarios de frases de `fase1_text_commands.py`. De ahí
`catalogo_comandos.py` arma las tools del agente y `generar_manual.py` el manual, así que el
parser, el prompt y el manual nunca se desincronizan.

### La tripulación

| Oficial | Alias | Área |
|---|---|---|
| T'Lara | timonel, piloto | Velocidad, rumbo, seguir objetivo |
| Korak | artillero, armas | Disparo, objetivos, sobrecarga, minas |
| Zheva | defensa, táctico | Alerta roja, escudos, camuflaje, ECM |
| Delon | ciencias | Escaneo profundo, reconocimiento |
| Grax | ingeniero | Sin comandos todavía |
| Pell | seguridad, marines | Sin comandos todavía (el abordaje requiere clicks) |
| Nima | comunicaciones | Sin comandos todavía |
| Computadora | — | Puede ejecutar cualquier comando |

## Tecnologías

| Pieza | Qué se usa |
|---|---|
| Lenguaje | Python 3.14 (en la Windows del juego) |
| Juego | Star Trek: Starfleet Command Gold Edition, en ventana con **DxWnd** |
| Modelo de voz | OpenAI Realtime, `gpt-realtime-2.1` (`gpt-realtime-2.1-mini` cuesta ~1/3) |
| Orquestación | **OpenAI Agents SDK** (`openai-agents`): agentes, tools y handoffs |
| Transcripción | `gpt-4o-mini-transcribe` (registro y modo por texto) |
| Fallback por texto | `gpt-4o-mini` con function calling, vía Agents SDK |
| Compuerta local | **Vosk**, modelo `vosk-model-small-es-0.42` (~40 MB, offline) |
| Voces y retratos | API de TTS y de imágenes de OpenAI, generados una vez y guardados |
| Inyección de teclado | `pydirectinput` (`SendInput` de Win32) |
| Foco de la ventana | `pygetwindow` + `ctypes` (`SetForegroundWindow`) |
| Panel web | `http.server` de la librería estándar, en `http://127.0.0.1:8765` |

### Librerías de Python

| Librería | Para qué |
|---|---|
| `openai-agents` | Agents SDK: sesión Realtime, agentes y tools |
| `openai` | Transcripción, TTS, imágenes y fallback |
| `pydirectinput` | Apretar teclas en el juego |
| `pygetwindow` | Encontrar y enfocar la ventana del juego |
| `sounddevice` | Captura de micrófono |
| `numpy` | Niveles de audio, detección de voz y saturación |
| `vosk` | Reconocer el nombre del oficial sin red |
| `soundfile` | Escribir WAV (modo web) |
| `keyboard` | Push-to-talk (`F12`) en el modo de la Fase 2 |
| `faster-whisper`, `ollama` | Backends locales viejos; quedan como respaldo y no se mantienen |

De la librería estándar: `asyncio`, `threading`, `queue`, `wave`, `http.server`, `ctypes`,
`winsound`, `unicodedata`, `re`.

## Setups: con juego, sin juego o sin nada

Elegí según lo que tengas a mano. Cada fila suma algo a la anterior.

| Setup | Qué necesitás | Qué ves | Gasta API |
|---|---|---|---|
| 1. Validar sin nada | Python + `openai-agents` (Mac o Windows) | Que cada frase cae en su comando y qué teclas apretaría | No |
| 2. Ver el prompt | Igual que el 1 | El texto exacto que recibe el modelo: instrucciones, tools y frases | No |
| 3. Calibrar el micrófono | + micrófono, `sounddevice`, `numpy`, `vosk` y el modelo de Vosk | Si la compuerta abre al oír "computadora" y cierra bien | No |
| 4. Voz sin juego | + API key de OpenAI | La tripulación entendiendo órdenes de verdad; las teclas se imprimen | Sí |
| 5. Comandos escritos | Windows + `pydirectinput`, `pygetwindow` (+ juego para ver el efecto) | El parser de reglas y las teclas, sin voz ni red | No |
| 6. Completo | Windows + juego en ventana + consola como Administrador | La nave obedeciendo por voz | Sí |

### 1. Validar sin nada (Mac o Windows)

```
pip install openai-agents
python scripts/fase3_agente_voz.py --self-test
```

Simula Windows y el teclado. Revisa que toda frase del catálogo caiga en su propio comando, que
los combos aprieten las teclas esperadas, la compuerta con audio sintético y una sesión Realtime
falsa con handoff. Tiene que terminar en `TODO OK`. Es lo primero a correr después de tocar
frases o combos.

### 2. Ver el prompt

```
python scripts/fase3_agente_voz.py --mostrar-prompt
```

Imprime lo que se manda a OpenAI y sale. Sirve para revisar qué frases ve el modelo de cada
comando y las reglas de palabras ambiguas.

### 3. Calibrar el micrófono, sin gastar

```
pip install sounddevice numpy vosk
python scripts/probar_microfono.py                   # lista micrófonos y mide nivel
python scripts/fase3_agente_voz.py --solo-compuerta  # --dispositivo N para elegir otro
```

Necesita el modelo de Vosk en `models/` (ver *Instalación*). No abre sesión con OpenAI: muestra
cuándo abriría y cerraría la compuerta, para ajustar umbrales sin pagar.

### 4. Voz sin juego (Mac o Windows)

```
python scripts/fase3_agente_voz.py --sin-juego
```

Corre la tripulación completa con la sesión Realtime real, pero con el teclado simulado: cada
orden imprime `-> Tecla: ...` o `-> Combo '...'` en vez de apretar nada. Es la forma de mostrar
cómo funciona sin el juego instalado. Abrí `http://127.0.0.1:8765` para ver al oficial que
contesta. En la Mac no suenan las voces grabadas de los oficiales (usan `winsound`, que es de
Windows); el panel sí anda.

### 5. Comandos escritos, sin voz (Windows)

```
python scripts/fase1_text_commands.py
```

Escribís la orden ("alerta roja y media máquina", "a la carga") y la ejecuta con el parser de
reglas, sin red. `ayuda` lista todos los comandos. Sin el juego abierto, las teclas van a la
ventana que tenga el foco: usalo con el juego, o solo para ver qué entiende el parser.

### 6. Completo (Windows + juego)

1. Abrí el juego en modo ventana con DxWnd y entrá a un skirmish.
2. En una consola **como Administrador**: `python scripts/fase3_agente_voz.py`.
3. Abrí `http://127.0.0.1:8765` al lado del juego.
4. Hablá: "computadora, preparar combate", "Korak, fijar objetivo", "computadora, a la carga".

### Versiones anteriores, todavía disponibles

`scripts/fase2_voice_commands.py` es el modo previo al Agents SDK: transcribe con
`gpt-4o-mini-transcribe`, interpreta con el parser de reglas y cae al fallback de `gpt-4o-mini`
si no entiende. Se elige con `MODO_ESCUCHA` dentro del archivo:

| `MODO_ESCUCHA` | Cómo se activa |
|---|---|
| `push_to_talk` | Mantener `F12` mientras hablás |
| `boton` | Mantener apretado el botón del panel web con el mouse |
| `activa` | Micrófono siempre abierto; se llama al oficial por su nombre |
| `web` | Igual que `activa`, pero el micrófono lo maneja el browser (cancela el eco de las voces) |
| `agente` | Delega en `fase3_agente_voz.py` (la versión actual) |

## Instalación (Windows)

1. Python 3.14 y la consola **como Administrador**.
2. Dependencias:

   ```
   pip install openai-agents openai pydirectinput pygetwindow sounddevice numpy vosk soundfile keyboard
   ```

3. Modelo de Vosk: bajar `vosk-model-small-es-0.42` de https://alphacephei.com/vosk/models y
   descomprimirlo en `models/` en la raíz del proyecto (está en el `.gitignore`).
4. La API key de OpenAI, por una de estas dos vías (nunca por línea de comandos):
   - variable de entorno `OPENAI_API_KEY`;
   - archivo `.env` en la raíz con `OPENAI_API_KEY=sk-...` (está en el `.gitignore`).
5. El juego en modo ventana con DxWnd, y la tecla `U` asignada a *Overload* en Options.

## Uso

```
python scripts/fase3_agente_voz.py                  # la tripulación por voz
python scripts/fase3_agente_voz.py --solo-compuerta # calibrar el micrófono sin gastar
python scripts/fase3_agente_voz.py --dispositivo N  # elegir micrófono
python scripts/fase3_agente_voz.py --mostrar-prompt # ver el prompt que se manda
python scripts/fase3_agente_voz.py --sin-juego      # voz real, teclas impresas
python scripts/fase3_agente_voz.py --self-test      # validar todo sin red, micro ni juego
python scripts/fase1_text_commands.py               # comandos escritos, sin voz
```

Abrí `http://127.0.0.1:8765` al lado del juego para ver al oficial que contesta. Cada orden se
dirige con un nombre: "computadora, preparar combate", "Korak, fuego".

El `--self-test` también corre en la Mac (simula Windows). Entre otras cosas, verifica que
ninguna frase del catálogo caiga en otro comando.

### Registro de audio

Cada apertura de la compuerta queda en `grabaciones/` como WAV, y `grabaciones/registro.txt` anota
duración, nivel, motivo de cierre y lo que se transcribió. Sirve para ver por qué una orden no se
tomó: corte de audio, saturación o una frase que no está en el catálogo.

## Estructura

| Archivo | Qué hace |
|---|---|
| `scripts/fase3_agente_voz.py` | Entrada principal: compuerta, sesión Realtime, self-test |
| `scripts/agentes.py` | Arma los agentes y las tools a partir del catálogo; el prompt |
| `scripts/fase1_text_commands.py` | Frases, combos, parser de reglas y ejecución de teclas |
| `scripts/catalogo_comandos.py` | Catálogo de comandos generado desde fase1 |
| `scripts/oficiales.py` | Tripulación: nombres, alias, qué comandos atiende cada uno, respuestas |
| `scripts/panel_web.py` | Panel web local con el retrato del oficial |
| `scripts/audio_enviado.py` | Guarda el audio enviado y `registro.txt` |
| `scripts/config.py` | De dónde sale la API key |
| `scripts/fase2_voice_commands.py` | Modo anterior: push-to-talk o browser + transcripción + parser |
| `scripts/stt_openai.py`, `scripts/llm_fallback.py` | Transcripción y fallback por texto del modo anterior |
| `scripts/generar_manual.py` | Genera `docs/manual_comandos.md` |
| `scripts/generar_voces.py`, `scripts/generar_retratos.py` | Generan una vez las voces y los retratos |
| `scripts/calibrar_*.py`, `scripts/probar_*.py`, `scripts/fase0_test_key.py` | Calibración y diagnóstico |
| `audio/oficiales/`, `images/oficiales/` | Voces y retratos generados |

## Límites conocidos

- **Sin internet no hay control por voz.** El 25/09 se descartaron los modelos locales
  (`faster-whisper`, Ollama): perdieron en latencia y en precisión contra la API.
- **Se paga por uso.** La compuerta existe para eso; el prompt con todas las frases suma ~3k
  tokens por sesión.
- **La tecla `` ` `` (Target Nearest Enemy) no llega al juego** desde `pydirectinput`. Se usa la
  `Y` (siguiente enemigo) en su lugar, que en un mano a mano da lo mismo.
- **Lo que en el juego es solo con mouse no se puede por voz todavía:** abordaje con marines,
  rayo tractor ofensivo y rumbo por ángulo. Hace falta medir las coordenadas de los clicks.
- **La velocidad es relativa:** "media máquina" son pulsaciones de `S`, no un valor leído del HUD.
- **Shuttles, weasels y minas** tienen que estar cargados en el Spacedock para que sus combos
  hagan algo. La mina nuclear (`Shift+M`) es solo para romulanos.

La historia del diseño (escenarios de una o dos máquinas, análisis de modelos locales, plan de
fases original) está en `ROADMAP.md` y en el historial de git de este archivo.
