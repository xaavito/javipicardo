# Instalación y setups

Cómo correrlo según lo que tengas a mano (sin nada, con micrófono, sin juego o con el juego completo) y cómo instalarlo.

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

## Comandos de uso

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

## Registro de audio

Cada apertura de la compuerta queda en `grabaciones/` como WAV, y `grabaciones/registro.txt` anota
duración, nivel, motivo de cierre y lo que se transcribió. Sirve para ver por qué una orden no se
tomó: corte de audio, saturación o una frase que no está en el catálogo.


---
[← Volver al README](../README.md)
