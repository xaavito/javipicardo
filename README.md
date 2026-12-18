# SFC Voice Commander

![SFC Voice Commander](images/image.png)

Control por voz de **Star Trek: Starfleet Command Gold Edition** (Windows). Le hablás a la
tripulación como capitán ("Korak, fuego al siguiente", "computadora, preparar combate") y el
sistema convierte la orden en pulsaciones de teclado reales sobre el juego.

Hoy el foco es el **skirmish**: pelea mano a mano, nave contra nave. Por eso los comandos más
trabajados son los de ataque, que encadenan varias teclas en una sola orden.

## En una línea

Micrófono → compuerta local con Vosk (solo abre al oír el nombre de un oficial) → sesión Realtime
de OpenAI con un agente por oficial (Agents SDK) → tool call → `pydirectinput` aprieta las teclas
en el juego → el oficial contesta por voz y en un panel web.

## Inicio rápido

```
pip install openai-agents
python scripts/fase3_agente_voz.py --self-test   # sin red, micro ni juego: tiene que dar TODO OK
python scripts/fase3_agente_voz.py --sin-juego   # voz real, las teclas se imprimen
python scripts/fase3_agente_voz.py               # en la Windows, con el juego
```

Lo que hace falta para cada uno está en [Instalación y setups](docs/setups.md).

## Índice

### Entender el proyecto

| Documento | Qué tiene |
|---|---|
| [Arquitectura](docs/arquitectura.md) | El circuito de una orden, combos y cadenas, la tripulación y qué hace cada script |
| [Tecnologías y librerías](docs/tecnologias.md) | Modelos de OpenAI, Agents SDK, Vosk, DxWnd y cada librería de Python con su uso |
| [Límites conocidos](docs/limites.md) | Lo que no se puede todavía (mouse, tecla `` ` ``, costo, consumibles) |

### Correrlo y jugar

| Documento | Qué tiene |
|---|---|
| [Instalación y setups](docs/setups.md) | Seis setups, de "sin nada" a "juego completo"; instalación, flags y registro de audio |
| [Manual de comandos](docs/manual_comandos.md) | Cada comando, su oficial, sus teclas y todas sus frases. Se genera con `scripts/generar_manual.py` |
| [Teclas del juego](docs/hotkeys_sfc2.md) | Hotkeys extraídas de los manuales oficiales |

### Seguimiento

| Documento | Qué tiene |
|---|---|
| [Pruebas](PRUEBAS.md) | Checklist de lo que hay que probar en la Windows, con lugar para anotar resultados |
| [Roadmap](ROADMAP.md) | Bitácora por fecha: qué se probó, qué funcionó y qué se decidió |
| [Sesiones de feedback](docs/feedback_sesiones.md) | Resumen de las charlas con Pato y qué se hizo con cada pedido |
| [Wishlist](WISHLIST.md) | Ideas a futuro, todavía no comprometidas |

La historia del diseño (escenarios de una o dos máquinas, análisis de modelos locales, plan de
fases original) está en el [Roadmap](ROADMAP.md) y en el historial de git de este archivo.
