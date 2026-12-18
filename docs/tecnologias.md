# Tecnologías y librerías

Modelos, servicios y librerías que usa el proyecto, y para qué sirve cada uno.

## Stack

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

## Librerías de Python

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


---
[← Volver al README](../README.md)
