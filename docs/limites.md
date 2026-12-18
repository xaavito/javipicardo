# Límites conocidos

Lo que hoy no se puede, o se puede con condiciones.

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


---
[← Volver al README](../README.md)
