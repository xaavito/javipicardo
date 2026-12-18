# Arquitectura

Cómo viaja una orden desde el micrófono hasta la tecla en el juego, qué son los combos, quién es quién en la tripulación y qué hace cada script.

## El circuito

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

## Comandos y combos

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

## La tripulación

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


---
[← Volver al README](../README.md)
