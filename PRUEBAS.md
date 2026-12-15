# Pruebas pendientes en la máquina Windows

Checklist de lo que hay que probar **en la PC del juego**, numerado y con
lugar para anotar la medición. Se actualiza cada vez que se hacen cambios que
requieren validación en vivo.

- Marcar `[x]` cuando se valide, y completar el campo **Resultado**.
- Los resultados confirmados se vuelcan después al `ROADMAP.md` (la bitácora
  histórica); este archivo es la **lista de trabajo del día**.
- Si algo falla, anotarlo igual: un "no funcionó" medido vale tanto como un OK.

> **Foco actual (25/09): nada de cronómetros.** La latencia ya se trabajó y se
> midió: la ejecución bajó de 1.75s a 0.43s y lo único que queda es el STT, que
> no se arregla midiéndolo otra vez. **Las pruebas nuevas van por lo
> cualitativo** — si se siente bien, si molesta, si se entiende — y por lo
> visual. Lo que sí se sigue anotando son **cuentas** (cuántos falsos positivos,
> cuántas veces falló) y el **costo**, que son decisiones, no benchmarks.

**Preparación (siempre):** juego abierto **desde DxWnd** · consola **como
Administrador** · misión con la nave pudiendo moverse.

### Qué necesita cada prueba (leer antes de arrancar)

No todas necesitan lo mismo, y varias fallan "porque sí" si el estado de la
partida no es el correcto — sobre todo las que dependen de tener un objetivo
seleccionado o energía de movimiento libre.

| Prueba | ¿Juego? | Estado de la partida que necesita |
|---|---|---|
| Pre-vuelo (`catalogo_comandos.py`, `oficiales.py`) | **No** | Nada. Corre en cualquier lado |
| #20 oficiales | No hace falta | Con el juego se ve además que la tecla llega; sin él, sólo el texto y la voz |
| #19 ambigüedad | **No** | Ninguno: justamente no tiene que mandar teclas |
| #10 no soportados | **No** | Ninguno: tampoco manda teclas |
| #15 velocidad % | **Sí** | Nave **libre de moverse**, fuera de combate para poder mirar el HUD |
| #4 evasivas | **Sí** | A **cuarto de máquina** (necesita 6 puntos de energía libres), **camuflaje apagado**, y el **Helm MFD abierto** |
| #8 targeting | **Sí** | **Varios contactos a la vista**, y al menos dos hostiles |
| #5 memoria de targets | **Sí** | **2-3 enemigos** distintos, para poder cambiar de objetivo y volver |
| #6 y #7 combos | **Sí** | Enemigos a distancia, con **espacio para acelerar** sin chocar |
| #16 fallback del LLM | No hace falta | Ninguno: lo que se mira es la consola |
| #9 STT | **Sí** | Cualquiera: se mira la transcripción, no el efecto |
| #13 STT local | No hace falta | Ninguno para medir latencia; con juego para confirmar que además ejecuta |
| #11 hotkeys | **Sí** | En el menú **Options → Hotkeys**, no en misión |
| #12 foco | **Sí** | Nave libre de moverse, y la consola **al frente** |
| #32 agentes, pasos 0-1 | **No** | Ninguno: self-test y calibración de la compuerta |
| #32 agentes, pasos 2-6 | **Sí** | Misión con **2-3 enemigos** y espacio para moverse |

> Las que dicen "No hace falta" igual conviene hacerlas con el juego abierto si
> ya está: no molesta, y de paso se confirma que la tecla llega.

---

## 🔴 Prioridad ALTA — bloquean o invalidan otras cosas

### ~~1. ¿"Seguir a esa nave" (Follow Target) vira la nave o solo la cámara?~~

- [x] **RESUELTA (13/09): VIRA LA NAVE y la persigue.** ✅

No es solo cámara. Es el **único comando por teclado que apunta la nave a un
objetivo** sin usar el mouse — la herramienta de movimiento por voz más útil
que tenemos. Los combos #6 y #7 quedan validados en su paso de rumbo.

> Consecuencia: baja la urgencia de la Fase 6 (rumbo por click con mouse), que
> era el plan previsto para resolver el direccionamiento.

### ~~2. Calibrar las pausas~~

- [x] **RESOLVED (17/09).** ✅ Minimums that worked: `PAUSA_POST_ENFOQUE`
      **0.2s** and `PAUSA_ENTRE_TECLAS` **0.03s**. Applied one step above, at
      **0.3s / 0.05s**.

Real saving: ~0.7s on **every** command and ~1.7s on the 8-key ones. A
single-key command drops from ~1.45s to ~0.55s of execution.

### ~~3. ¿Se arregló el delay del primer comando?~~

- [x] **RESOLVED (17/09).** ✅ The warm-up does its job: it absorbs the 4.23s
      of API connection at startup, and **execution** is a constant 1.45s from
      the very first command.

What is left (STT 3.12s on the first against 2.15-2.57s afterwards) is API
variance, not lazy initialization.

### ~~18. La pausa interna de pydirectinput (`PAUSE = 0`)~~ — RESUELTA

**Why it matters:** the 17/09 numbers put execution at 0.76s for one key and
1.88s for "media máquina", far above what our own pauses explain.
`pydirectinput` sleeps 0.1s after **every** elementary call, and a `press()`
is three of them, so it was adding **~0.3s per key**. It is now 0, and our
calibrated `PAUSA_ENTRE_TECLAS` does the spacing.

**Careful:** the calibration in test #2 ran with that hidden 0.3s in place, so
the real gap between keys was ~0.35s. With `PAUSE = 0` it drops to 0.05s,
which was never tested. **A dropped key is what to watch for**, and that is
why this goes first: if keys get dropped, every other test of the day lies.

**How to test it, in this order:**
1. "alerta roja" → the game must react. Expected `ejecucion:` ~0.45s (0.76s
   yesterday).
2. "alto total", then "media máquina" → **count the speed steps on the HUD**:
   it has to land on the same speed as before, not short. Expected
   `ejecucion:` ~0.6s (1.88s yesterday).
3. Repeat step 2 five times. This is the risky one: 4 presses 0.05s apart.
4. "alpha strike" → it has to fire. `shift`+`z` is the most fragile one.
5. "ataquen con todo" → ECM **and** alpha strike, both.

- [x] **RESUELTA (17/09), los 5 pasos.** ✅ **Ninguna tecla se perdió**, ni en
      las secuencias de velocidad ni con modificador: "alpha strike"
      (`shift`+`z`) y "ataquen con todo" (ECM + alpha strike) andan los dos,
      que eran los casos frágiles.
- [x] **Mediciones, clavadas en lo predicho:** **0.43s** una tecla (era
      0.76s), **0.65-0.69s** "media máquina" (era 1.88s), **0.86-0.89s** "alto
      total", que son 8 teclas.

Con esto la etapa de ejecución queda cerrada: de 1.75s originales a **menos de
0.5s** en un comando de una tecla. Todo lo que queda de latencia es el STT
(prueba #13).

> Si alguna vez empieza a perderse una tecla: `PAUSA_INTERNA_PYDIRECTINPUT` en
> `fase1_text_commands.py`, subirla a `0.02`, después `0.05`, y en último caso
> volver a `0.1` y re-correr `calibrar_latencia.py`.

### 13. STT local (`tiny`) vs. la API — DESTRABADA, y es la primera

> ❌ **DESCARTADA (25/09): se decidió que todo va online, contra OpenAI.**
> Ya no hay modelo local en el plan, así que esta prueba no tiene a quién
> comparar. Queda el registro de la primera vuelta más abajo, que es un dato
> útil igual: `tiny` perdió en latencia **y** en precisión.
>
> **Lo que esta prueba venía a resolver y quedó sin resolver:** el STT local
> era la respuesta al costo de tener el micrófono siempre abierto. Sin él, la
> compuerta es el **botón / hover**, que ya está hecho — se paga sólo lo que se
> dice a propósito. La escucha permanente (#25b) queda como modo disponible
> pero **no recomendado**, hasta ver el costo por minuto.
>
> **25/09: micrófono físico cableado.** Esta prueba esperaba exactamente eso.
> Es la más importante por dos razones que se suman: es la última palanca
> grande de latencia (el STT es ~80% de un comando), y es lo que hace **gratis**
> a la escucha activa — con micrófono abierto hay que transcribir todo lo que
> se oye, y con la API eso se paga por frase.

**Método:** medir **las dos** con el mismo micrófono. Los ~2s de referencia que
tenemos son del Bluetooth, así que no sirven de comparación. Primero la API con
el micrófono nuevo, después el local, con **las mismas 5 frases**.

#### Paso 0 · El micrófono

```
python scripts\probar_microfono.py
```
1. Anotá el **número** del micrófono nuevo y ponelo en `DISPOSITIVO_ENTRADA`
   (en `fase2_voice_commands.py`). Si es el default, dejalo en `None`.
2. Anotá el **RMS con la sala en silencio**: ______ dBFS. Es el piso para
   `UMBRAL_VOZ` de la escucha activa.
3. Hablá durante los 4 segundos y confirmá que dice *"OK, el micrófono captura
   voz"*.

#### Paso 1 · Referencia con la API (micrófono nuevo)

Con `STT_BACKEND = "openai"` y `MODO_ESCUCHA = "push_to_talk"`:
```
python scripts\fase2_voice_commands.py
```
Decí estas cinco, una por una, y anotá el campo `STT:` de la línea `[tiempos]`:

| Frase | `STT:` | ¿Transcribió bien? |
|---|---|---|
| "alerta roja" | ______s | ⬜ |
| "media máquina" | ______s | ⬜ |
| "alpha strike" | ______s | ⬜ |
| "escudos al máximo" | ______s | ⬜ |
| "objetivo más cercano" | ______s | ⬜ |

#### Paso 2 · Instalar el local

```
pip install faster-whisper
```

#### Paso 3 · Cambiar el backend

En `scripts\fase2_voice_commands.py`:
```python
STT_BACKEND = "local"
MODEL_SIZE  = "tiny"
```

#### Paso 4 · Primera corrida (descarga)

```
python scripts\fase2_voice_commands.py
```
La primera vez baja ~75 MB y dice *"Cargando modelo Whisper 'tiny'"*. Eso pasa
**al arrancar**, no en cada comando.

- [ ] Cuánto tardó en cargar el modelo: ______s *(sólo la primera vez incluye
      la descarga)*

#### Paso 5 · Las mismas cinco frases

| Frase | `STT:` local | ¿Transcribió bien? |
|---|---|---|
| "alerta roja" | ______s | ⬜ |
| "media máquina" | ______s | ⬜ |
| "alpha strike" | ______s | ⬜ |
| "escudos al máximo" | ______s | ⬜ |
| "objetivo más cercano" | ______s | ⬜ |

#### Resultado de la primera vuelta (25/09) — y por qué hay que repetirla

| | API | local `tiny` sin afinar |
|---|---|---|
| 2.91 · 1.98 · 1.94 · 2.48 · 2.80 | **2.42s** prom. | |
| 1.79 · 2.41 · 2.43 · 2.59 · 4.16 | | **2.68s** prom. |
| Precisión | correcta | **mala, ejecutó otros comandos** |

Se midió `faster-whisper` **con los valores por defecto**, que están pensados
para transcribir audio largo. El principal sospechoso es `beam_size=5`. Ya se
afinó (`beam_size=1`, `cpu_threads`, `vad_filter`), así que **la segunda vuelta
mide otra cosa**:

- [ ] `git pull` y repetir los pasos 4 y 5 con el afinado puesto
- [ ] Si la latencia baja pero la precisión sigue corta: `MODEL_SIZE = "base"`
- [ ] Si `base` acierta pero tarda: probar `PROMPT_EN_LOCAL = False`, que en
      modelos chicos el prompt largo puede estorbar más de lo que ayuda

#### Paso 6 · Leer el resultado

- [ ] **Latencia:** API ______s vs. local ______s
- [ ] **Precisión:** API ___/5 vs. local ___/5
- [ ] ¿El `TOTAL` de un comando bajó de ~3s a menos de 1s?

**Si `tiny` transcribe mal:** `MODEL_SIZE = "base"` (~145 MB) y repetí el paso
5. Si `base` tampoco alcanza, `small` (~480 MB). Volver a la API es el último
recurso, porque deja la escucha activa pagando por frase.

> **Nota:** el backend local ahora también usa el vocabulario del juego
> (`initial_prompt`), igual que la API. Sin eso la comparación era injusta —
> `tiny` competía sin el sesgo que sí tenía el de nube.

### ~~17. Guard against the STT echoing its prompt~~

- [x] **RESOLVED (17/09).** ✅ Both guards fired several times each
      (`[grabacion de 0.00s...]` on taps, `[!] La API devolvio el prompt...`
      on silent holds) and **no spurious key reached the game**.

Side effect found and fixed: the warm-up at startup also sends silence, so it
printed that same warning on every run. `precalentar()` now calls the API
without the prompt, which also makes the warm-up cheaper.

---

## 🟡 Prioridad MEDIA — funcionalidad nueva sin validar

### 4. Numpad — "maniobras evasivas" no hace nada visible

**Status (17/09):** the key reaches the game (`-> Tecla: divide`) but nothing
visible happens and nothing appears selected. Two hypotheses were on the
table, and **#4b killed one of them**: numpad keys do arrive (Orbit and Follow
both work), so this is not about key delivery. What is left is the conditions
the manual puts on EM (SFCfullMan pages 102 and 140):

- EM **costs 6 points of movement energy**: with no spare energy it does not
  engage at all.
- It **cannot run together with the cloaking device**, they are exclusive.
- The effect is not a showy zigzag, it is "small, swift course changes". What
  does show is the **restrictions**: no shuttles/fighters/missiles/plasma, no
  mines/transporters/tractors, turn rate down by 1.
- Turning it **off** needs the "Normal Maneuvering" button on the Helm MFD,
  which **has no hotkey**.

**How to test it, in this order:**
1. **"cuarto de máquina"**, not full speed: EM needs 6 points of movement
   energy spare, and at full speed there may be none.
2. Confirm the cloak is **off** (if "camuflaje" was used earlier, EM will
   never engage).
3. Open the **Helm Officer MFD** and watch its Erratic button while saying
   "maniobras evasivas". **That button is the real result of this test**: if it
   lights up, the key works and the effect is just subtle.
4. Say "maniobras evasivas" a second time → check whether it toggles off or
   stays on. If it stays on, by voice we can turn it on and **not** off, which
   decides whether it belongs in a combo at all.
5. If the button never lights up even at low speed with no cloak, then the
   binding is the last suspect: check Options → Hotkeys for what `Numpad /` is
   actually bound to in this edition. Note this is now unlikely, since the
   other two numpad keys do work.

**Resultado 24/09:** la consola manda `divide` pero en el juego no pasa nada,
ni se ilumina nada.

**Hipótesis nueva, y encaja con todo lo medido:** de las tres teclas de numpad,
las dos que funcionan (`–` Orbit, `*` Follow) son teclas **normales**, y la
única que falla (`/`) es la única **extendida** — su scancode `0x35` necesita
el flag `E0` para distinguirse de otra tecla. Si `pydirectinput` no lo manda,
el juego recibe una tecla distinta, que es exactamente el síntoma.

**El test que lo decide, 5 segundos:** apretá **físicamente** el `/` del
teclado numérico con el juego en foco.
- Si a mano **sí** funciona → es el flag extendido, y se arregla mandando esa
  tecla con `SendInput` directo por `ctypes`.
- Si a mano **tampoco** → el binding del juego es otro: mirar Options → Hotkeys.

- [ ] A mano funciona: ⬜ sí (es el flag) · ⬜ no (es el binding)
- [ ] Erratic: ⬜ the MFD button lights up · ⬜ nothing at all
- [ ] Does saying it twice turn it off? ⬜ yes, it toggles · ⬜ no, it stays on

### ~~4b. Orbit Target: los manuales dicen teclas distintas~~

- [x] **RESUELTA (17/09): `subtract` (Numpad `–`) orbita.** ✅ Vale
      `SFCfullMan` p.159; el `.` de `SFCquick` p.24 es errata. Escrito en
      `docs/hotkeys_sfc2.md` y en la constante `TECLA_ORBITAR`.

**Corolario que acota la #4:** con Orbit (`–`) y Follow (`*`) confirmados,
**las teclas del numpad sí llegan al juego**. Si "maniobras evasivas" (`/`) no
hace nada, ya no hay que sospechar de `pydirectinput` ni del hotkey — queda
sólo la hipótesis de las condiciones de EM.

### 5. Memoria de targets (seguir a UNA nave concreta)

**Cómo probarlo, en orden:**
1. "siguiente enemigo" → hasta la nave que quieras
2. "guardar objetivo uno" (`ctrl+5`)
3. Cambiar de target varias veces a propósito
4. "objetivo uno" (`5`) → ¿volvió a **esa misma** nave?

- [ ] **Resultado:** ⬜ funciona · ⬜ falla en el paso ____
- Notas (¿`ctrl+5` llega bien al juego?):

### 6. Combo "vamos al enemigo más cercano"

Secuencia esperada: `` ` `` → `Numpad *` → 6× `s`

- [ ] Selecciona el enemigo más cercano
- [ ] Pone rumbo hacia él *(depende de la prueba #1)*
- [ ] Acelera a ~3/4 de máquina
- Notas:

### 7. Combo "busca un enemigo"

Secuencia esperada: `y` → `Numpad *` → 6× `s`

- [ ] Cicla a un enemigo
- [ ] Al repetirlo, **va rotando** entre enemigos distintos
- [ ] Pone rumbo y acelera
- Notas:

### 8. Targeting nuevo

| Comando | Tecla | ¿Funciona? |
|---|---|---|
| "siguiente enemigo" (solo enemigos) | `y` | [x] 17/09 |
| "enemigo anterior" | `shift+y` | [x] 17/09 |
| "objetivo anterior" | `shift+t` | [ ] |
| "deseleccionar objetivo" | `\` | [ ] 17/09: came out as "deseleccionar **a** objetivo" and was not recognised; synonym added, retest |

- [x] "siguiente objetivo" (`t`) also confirmed working on 17/09
- Notas:

### 9. STT nuevo: ¿mejoró precisión y latencia?

**Qué se cambió:** `whisper-1` → `gpt-4o-mini-transcribe`, + vocabulario del
juego vía `prompt`, + `temperature=0`.

**Cómo probarlo:** decir estas frases y ver si las transcribe bien:

| Frase dicha | ¿Transcribió bien? |
|---|---|
| "media máquina" | [x] 17/09 |
| "alerta roja" | [x] 17/09 |
| "alpha strike" | [x] 17/09 |
| "escudos al máximo" | [x] 17/09 — came out as "escudos **a** máximo", which the parser did not have; added as a synonym |
| "maniobras evasivas" | [ ] |

- [x] **Average STT latency:** ~2.3s (1.7-3.1s) — **well above** the estimate,
      see test #13
- [ ] Only "maniobras evasivas" left
- Notas (palabras que sigue transcribiendo mal → agregar a
  `PROMPT_VOCABULARIO`):

### 10. Mensajes de comandos no soportados

- [ ] "alerta amarilla" → explica que existe en el HUD pero sin tecla
- [ ] "interceptar" → explica que es del Helm MFD y sugiere alternativas
- [ ] Confirmar que **no** tarda (no debería llamar al LLM)
- Notas:

### 15. Speed by explicit percentage — el % no llega donde debería

**Why it matters:** "velocidad al 70 por ciento" was parsed but sent no key at
all, so the order was silently dropped. It now rounds to the closest of the 5
levels (70% -> level 3, ~75%). Rounding is all we can do before Fase 3, so
what needs checking is whether it feels right while playing.

**How to test it:** say each phrase and watch the HUD.

**Resultado 24/09:** `alto total` anda; `velocidad al 70 por ciento` **no
llega a 3/4**. La causa no es el redondeo sino que **nunca se midió cuántos
pasos tiene el acelerador de la nave**: las 6 pulsaciones salían de un `8` que
se eligió a ojo en la Fase 1. Ahora `STEPS_VELOCIDAD` se deriva de
`PASOS_HASTA_MAXIMA`, y ese número se mide con `calibrar_velocidad.py`.

**Antes de repetir esta prueba:**
1. `python scripts\calibrar_velocidad.py` — acelera de a una pulsación y te
   pregunta cuándo dejó de subir. Juego abierto, nave libre, HUD a la vista.
2. Poné el número que te dé en `PASOS_HASTA_MAXIMA`, en
   `fase1_text_commands.py`.
3. Recién ahí volvé a la tabla de abajo.

| Phrase | Expected level | Did the ship react? |
|---|---|---|
| "velocidad al 70 por ciento" | 3 (6x `s`) | [ ] |
| "velocidad al 50 por ciento" | 2 (4x `s`) | [ ] |
| "velocidad al 10 por ciento" | 0 (8x `a`) | [ ] |

- [ ] Is rounding to the nearest quarter enough, or is the exact % missed?
- Notes:

### 16. LLM fallback live (never tested) + the commands it was missing

**Why it matters:** the fallback has been implemented since Fase 4 but was
never run against the real API. On top of that, the catalog the LLM sees was
out of sync with the parser: 16 commands the parser understood were missing
from it (cycling enemies, cycling backwards, deselecting, orbiting, erratic
maneuvers and the whole target memory). It now exposes 32 tools.

**How to test it:** say free-form phrases the parser does NOT recognise, to
force the fallback (the console prints "consultando al LLM").

| Phrase (deliberately odd) | Command it should pick | Right? |
|---|---|---|
| "che, dale una vuelta alrededor de esa nave" | orbitar | [ ] |
| "esquivá como puedas" | maniobras evasivas | [ ] |
| "acordate de esta nave en la ranura dos" | guardar objetivo dos | [ ] |
| "pasá al siguiente hostil" | siguiente enemigo | [ ] |
| "soltá el blanco" | deseleccionar objetivo | [ ] |

- [x] **17/09 — first live runs:** it declined correctly on "Me llamo Akira"
      (no tool called) and answered "Seguir enemigo" with cycling, which was
      **wrong** — that one is now a parser synonym for Follow Target.
- [ ] **404s to chase:** two calls died with `Error code: 404` in 0.19s while
      others worked in 0.88-1.45s, so it is intermittent rather than a bad
      model name. The message now prints the exception type, the model and the
      body. Say **"esquivá como puedas"** three times and **"che, dale una
      vuelta alrededor de esa nave"** three times, and paste whatever the
      `detalle:` line says.
- [ ] **First fallback latency:** ______s · **second:** ______s
      *(the OpenAI client is cached now, so the first one should not be slower
      than the rest — write it down if it still is)*
- [ ] Run `python catalogo_comandos.py` and confirm it reports "Cobertura OK"
      and 32 commands
- Notes:

### 19. Palabra suelta ambigua: que no adivine — casi cerrada

**Why it matters:** on 17/09 the STT clipped "media máquina" down to
"Máquina.", the parser did not know it, and **the LLM guessed "cuarto de
máquina"** — so half a word accelerated the ship. Guessing wrong is worse than
doing nothing. A single ambiguous word now answers with the alternatives and
presses no key, without spending an LLM call either.

**How to test it:**
1. Say just **"máquina"** → expected: `es ambiguo, no se ejecuta nada` plus
   the list of speeds. **No** `[consultando al LLM]` line, and no reaction in
   the game.
2. Same with **"velocidad"**, **"objetivo"**, **"escudos"** and **"alerta"**.
3. Then say "media máquina" and "alerta roja" in full → they have to keep
   working exactly as before.
4. Force a truncated phrase on purpose: start talking a beat after pressing
   F12, so only the tail is recorded. Whatever comes out, the ship must not
   move unless the transcription really is a full command.

- [x] **24/09:** las cinco palabras sueltas piden desambiguación correctamente.
- [ ] Falta confirmar que **no** aparece `[consultando al LLM]` en ninguna, y
      el caso de la frase cortada por voz.
- [ ] Any other fragment the STT produces often → tell me and it goes in
      `FRASES_AMBIGUAS`
- Notes:

### 20. Los oficiales contestan (texto, y voz si están los wav)

**Why it matters:** first piece of Pato's agenda that can be shown without the
browser or the server existing. The answers are acknowledgements only — "sí,
capitán" — so the phrase set is fixed and small, which is why the audio is
generated once to disk instead of synthesised live: better voices, no per-use
cost, and playing a file adds ~0ms to a command.

**How to test it, text first (needs nothing installed):**
1. `python scripts\fase1_text_commands.py`
2. "alerta roja" → **Sunek** answers · "media máquina" → **T'Lara** ·
   "disparar" → **Korak** · "escaneo profundo" → **Delon**
3. Something unknown ("hola qué tal") → **Computadora** says it does not know
   how; "máquina" → it asks you to be more precise.
4. Confirm the answer comes **after** the key, never before.

**Then the voice:**
5. `python scripts\generar_voces.py` (once, needs `OPENAI_API_KEY`). It writes
   21 wav files to `audio/oficiales/`.
6. Repeat step 2 and listen. The voices should be different per officer.
7. Check it does not get in the way: the sound plays **async**, so the next
   command should not have to wait for it.

- [x] **24/09, texto:** el oficial correcto contesta en todos los casos.
- [x] **24/09, audio: RESUELTO.** ✅ Sonaron las voces correctas de cada
      oficial. La prueba #20 queda cerrada: el oficial que corresponde al
      comando contesta, por texto y con su voz.
- [ ] Voice: ⬜ sounds · ⬜ nothing plays · ⬜ it plays but lags the command
- [ ] Portraits: ⬜ the 7 came out usable · ⬜ some need their RAZAS entry
      tweaked and a `--rehacer` (say which)
- [ ] Do the voices work with the game audio on, or do they get buried?
- [ ] `VOZ_ACTIVADA = False` in `oficiales.py` turns the audio off and leaves
      the text
- Notes (phrases to change, voices that do not fit the character):

### ~~21. Micrófono Bluetooth: fase2 dejó de escuchar~~

**Por qué importa:** al conectar un auricular BT con micrófono, `fase2` no
capta nada. Windows expone **cada auricular BT como dos dispositivos**: el
perfil **A2DP** (buen sonido, **sin micrófono**) y el **HFP/Hands-Free** (hay
micrófono, pero la salida baja a calidad teléfono). Si Windows quedó en A2DP,
el micrófono no existe para las aplicaciones y se graba silencio **sin ningún
error**.

**Cómo probarlo:**
1. `python scripts\probar_microfono.py`
2. Mirá la lista: tiene que aparecer el auricular **con canales de entrada** y
   con `16000 Hz mono: OK`. Si aparece dos veces, el que sirve es el que dice
   *Hands-Free* o *Headset*, no el que dice *Stereo*.
3. Mientras graba los 4 segundos, **hablá**: la barra de nivel tiene que
   moverse.
4. Si el default no es el que querés: `python scripts\probar_microfono.py 3`
   (el número que muestra la lista) y probá ése.
5. Cuando encuentres el bueno, ponelo en `fase2_voice_commands.py`:
   `DISPOSITIVO_ENTRADA = 3`

- [x] **25/09: reemplazado por un micrófono físico cableado**, que evita el
      códec Bluetooth por completo. Correr `probar_microfono.py` para fijarlo
      en `DISPOSITIVO_ENTRADA`.
- [x] **RESUELTA (24/09):** el micrófono quedó andando. Queda anotado que el
      **reconocimiento es pobre con el BT**, lo cual es esperable: en perfil
      Hands-Free el micrófono va comprimido a calidad teléfono, que es justo
      lo que más le cuesta a un STT. Se va a reintentar con otros micrófonos.
      **Consecuencia:** la prueba #13 (STT local vs. API) queda **en espera de
      un micrófono decente** — con audio de teléfono el micrófono domina el
      resultado y la comparación no mide lo que se quiere medir.
- [ ] ¿Windows lo puso en Hands-Free automáticamente, o hubo que forzarlo en
      Configuración → Sonido?
- **Ojo con la contrapartida:** en modo Hands-Free, **la voz de los oficiales
  también suena a teléfono**, porque es el mismo dispositivo. Si molesta, la
  salida se puede dejar en los parlantes y usar el BT sólo como micrófono.
- Notas:

### 22. Aparece una nave: marcarla como objetivo e ir hacia ella

**No es para ahora** — queda anotada para cuando haya tiempo de jugar en serio.

**Qué se quiere saber:** en medio de una misión aparece un contacto nuevo.
¿Qué se dice para que la nave lo tome como objetivo y navegue hasta él?

**Lo que hay hoy**, y por qué puede no alcanzar:

| Comando | Qué hace | Cuándo falla |
|---|---|---|
| `vamos al enemigo mas cercano` | `` ` `` + Follow + 6× `s` | Si el que apareció **no es el más cercano**, te manda a otro |
| `busca un enemigo` | `y` + Follow + 6× `s` | Cicla al **siguiente** del ciclo, no al que vos viste. Puede tardar varios intentos |
| A mano | `siguiente enemigo` hasta verlo seleccionado → `seguir a esa nave` → `media maquina` | Funciona siempre, pero son tres órdenes y hay que mirar el HUD entre una y otra |

**La limitación de fondo, que conviene tener presente:** el sistema **es
ciego**. No sabe qué naves hay ni cuál apareció — sólo el jugador lo ve en
pantalla. Por eso "esa nave" únicamente puede significar *el objetivo que está
seleccionado ahora*. Para que exista un "marcá la que acaba de aparecer" haría
falta leer el HUD (la misma familia de problema que la Fase 3 y la Fase 6).

**Cómo probarlo:**
1. Misión con enemigos que **entren en escena** en distintos momentos, no todos
   al principio.
2. Cuando aparezca uno nuevo, probar `vamos al enemigo mas cercano` y anotar si
   agarró **ése** o agarró otro.
3. Si agarró otro: probar `busca un enemigo` y contar **cuántas veces** hay que
   repetirlo hasta llegar al que querías.
4. Probar la vía manual de tres órdenes y comparar cuál se siente mejor jugando.
5. Una vez enganchado, mirar si **Follow lo sigue** cuando el enemigo maniobra,
   o si hay que volver a darle rumbo.

- [ ] ¿El combo agarra al que apareció, o a otro? ______
- [ ] Repeticiones de `busca un enemigo` hasta el correcto: ______
- [ ] ¿Follow lo mantiene mientras el enemigo maniobra? ⬜ sí · ⬜ se pierde
- [ ] ¿Cuál de las tres vías se siente mejor jugando?
- Notas (si se extraña un comando que hoy no existe, anotarlo acá):

### 23. El panel web: que aparezca la cara del oficial

> **25/09: la página pasó a estilo LCARS**, la interfaz de las consolas de TNG.
> Además del look, el **color de acento cambia según la división del oficial**
> que está hablando: rojo para mando (T'Lara), dorado para operaciones (Korak,
> Zheva, Grax, Pell, Nima) y azul para ciencias (Delon). Sale del mismo campo
> `uniforme` del plantel, así que es el mismo dato que decide el color del
> uniforme en su retrato.
>
> Al reprobarla, mirá también:
> - [ ] ¿Se lee bien al lado del juego, o el negro sobre negro confunde?
> - [ ] ¿El acento cambia de color al cambiar de oficial?
> - [ ] La tipografía condensada sale de las fuentes que Windows ya trae
>       (Arial Narrow / Haettenschweiler). ¿Se ve condensada o cayó en una
>       genérica?


**Por qué importa:** es el punto 5 de Pato en su versión mínima, y junta sus
puntos 2, 3 y 5 en una sola demo — decís una orden y aparece el retrato del
oficial que contesta, con su frase. Sin instalar nada: todo librería estándar.

**Preparación:** `git pull` primero. Los retratos tienen que estar en
`images/oficiales/` (7 archivos).

**Pasos:**
1. `python scripts\fase1_text_commands.py`
2. En las primeras líneas tiene que aparecer:
   `Panel de la tripulacion: http://127.0.0.1:8765`
3. Abrí esa URL en el browser. Debería decir *"Esperando órdenes, capitán"*.
4. Acomodá el browser **al lado** de la ventana del juego (o en otro monitor).
5. Escribí, uno por uno, y mirá el panel después de cada uno:

| Escribís | Tiene que aparecer |
|---|---|
| `alerta roja` | **Zheva** (andoriana, uniforme dorado) |
| `media maquina` | **T'Lara** (vulcana, uniforme rojo) |
| `disparar` | **Korak** (klingon) |
| `escaneo profundo` | **Delon** (trill, uniforme azul) |
| `hola que tal` | **COMPUTADORA**, sin retrato |
| `ayuda` | **nada cambia** — la ayuda no lleva acuse de recibo |

6. Repetí un comando ya usado: la frase puede cambiar (hay variantes por
   oficial), el retrato no.

- [ ] **Resultado:** ⬜ aparecen bien · ⬜ el panel no carga · ⬜ carga pero no
      cambia · ⬜ falta algún retrato
- [ ] ¿La ventana del browser le roba el foco al juego? *(no debería: el panel
      sólo pregunta el estado, no toca nada)*
- [ ] ¿Se ve bien al lado del juego, o hay que achicarlo?

**Si algo falla:**
- No aparece la línea de la URL → `PANEL_WEB` está en `False` en `oficiales.py`
- La URL no abre → el puerto 8765 está ocupado; lo dice en la consola al
  arrancar. Se cambia `PUERTO` en `panel_web.py`
- Carga pero el retrato sale roto → falta ese PNG en `images/oficiales/`
- Carga y no cambia nunca → el panel está andando pero no le llega nada;
  fijate si la consola imprime la línea `[Nombre] frase`

**Después, por voz:** lo mismo con `fase2_voice_commands.py`. Es el mismo
panel: la voz no tiene ejecutor propio, usa el de la Fase 1.

#### 23b. El audio ahora lo reproduce la página

**Qué cambió:** si hay una página del panel abierta, **el audio lo toca el
browser**, no Python. Si no la hay, lo sigue tocando Python como antes. El
sistema lo detecta solo: la página pregunta el estado cada 300ms, y si hace más
de 3 segundos que nadie pregunta, se da por cerrada.

**Y el foco:** por **voz**, el script ya **no le devuelve el foco a la
consola** — se queda en el juego, que es donde tiene que estar. Por texto sigue
volviendo, porque ahí sí hay que seguir escribiendo.

**Pasos:**
1. Con el panel abierto, dar una orden. La primera vez el browser **bloquea el
   audio** y aparece un cartel **"🔊 Activar sonido"**: click en cualquier lado
   y listo, no vuelve a aparecer.
2. Confirmar que la voz **se escucha una sola vez**, no dos.
3. Cerrar la pestaña del panel, esperar 3 segundos y dar otra orden → la voz
   tiene que volver a salir por Python.
4. Volver a abrir el panel y dar otra → vuelve a salir por el browser.
5. Por voz (`fase2`), después de una orden: **el foco tiene que quedar en el
   juego**, no saltar a la consola.

- [ ] ⬜ se escucha una vez · ⬜ se escucha doble · ⬜ no se escucha
- [ ] El cartel de activar sonido: ⬜ apareció y se fue con un click · ⬜ no
      apareció (ya habías tocado la página) · ⬜ quedó trabado
- [ ] Con el panel cerrado, ¿vuelve el audio por Python? ⬜ sí · ⬜ no
- [ ] Por voz, ¿el foco se queda en el juego? ⬜ sí · ⬜ salta a la consola
- **Ventaja de tener el audio en el browser:** se le puede mandar a un
  dispositivo distinto del juego, y el volumen se regula aparte.

### 24. Regenerar los dos retratos que quedaron con defectos

**Pendiente desde el 22/09**, los prompts ya están corregidos y pusheados:

- **`comunicaciones.png` (Nima)** — salió con **ojos normales y orejas
  puntiagudas**, o sea que lee como vulcana. Los ojos completamente negros son
  el rasgo betazoide y se perdieron.
- **`defensa.png` (Zheva)** — salió con la **variante invertida del uniforme**
  (hombros de color, pecho negro). Es la única del plantel así y se nota al
  ponerlas juntas.

**Pasos:**
1. `del images\oficiales\comunicaciones.png images\oficiales\defensa.png`
2. `python scripts\generar_retratos.py` — regenera sólo esas dos, las otras
   cinco no se tocan
3. Pusheá y avisame, que las miro

- [ ] Nima: ⬜ ojos negros y orejas redondas · ⬜ sigue igual
- [ ] Zheva: ⬜ uniforme como el resto · ⬜ sigue invertido

### 25. Los dos modos nuevos: botón del panel y escucha activa

`MODO_ESCUCHA` en `fase2_voice_commands.py` ahora tiene tres valores. El de
siempre (`"push_to_talk"`) sigue igual.

#### 25a · Modo `"boton"` — sin teclas físicas

El audio lo sigue grabando Python; la página sólo avisa cuándo empezar y
cuándo terminar. Pensado para cuando ya estás con el mouse en el juego.

1. `MODO_ESCUCHA = "boton"` en `fase2_voice_commands.py`
2. Correr `fase2`, abrir el panel
3. Abajo del retrato aparece **🎙 Mantené apretado para hablar**
4. Apretá con el mouse **sin soltar**, decí `alerta roja`, soltá
5. El botón se pone rojo mientras graba

- [x] **25/09: el botón desaparecía después del primer comando.** No se
      ocultaba: la página tenía alto fijo con `overflow:hidden`, y al aparecer
      un oficial el contenido pasaba el alto de la ventana y lo recortaba abajo,
      sin scroll para llegar. Corregido — el botón ahora va **fijo al viewport**
      y no depende de cuánto contenido haya arriba, y el retrato se mide también
      contra el alto de la ventana para no empujar nada afuera.
- [ ] Reprobar después del `git pull`: dar 3-4 órdenes seguidas y confirmar que
      el botón sigue ahí **siempre**, y que en una ventana chica tampoco se va
- [ ] ⬜ graba y ejecuta · ⬜ el botón no aparece · ⬜ aparece y no graba
- [ ] ¿Se corta el principio de lo que decís? *(si pasa, hay que hablar un
      instante después de apretar)*
- [ ] ¿Molesta que el click le saque el foco al juego?

**25/09 · activación por hover** (`ACTIVAR_POR_HOVER = True` en
`panel_web.py`): con sólo pasar el mouse por encima, sin click. La ventaja real
es que **el hover NO le roba el foco al juego y el click sí**. La contra es que
el mouse cruza el botón yendo a otro lado, así que hay dos retardos:
`ESPERA_PARA_ENTRAR_MS = 250` (hay que quedarse encima antes de arrancar) y
`ESPERA_PARA_SALIR_MS = 350` (sigue grabando un momento al salir, para que un
temblor no te corte la frase).

- [ ] ⬜ arranca al pasar el mouse · ⬜ no arranca · ⬜ arranca solo al cruzarlo
- [ ] **Lo que hay que medir:** jugando normal, ¿cuántas veces arrancó sola por
      cruzar el botón? ______ en ____ minutos
- [ ] Si arranca de más: subir `ESPERA_PARA_ENTRAR_MS` a 400-500
- [ ] Si te corta frases: subir `ESPERA_PARA_SALIR_MS`
- [ ] ¿Se confirma que **no** le saca el foco al juego, a diferencia del click?

#### 25b · Modo `"activa"` — micrófono siempre abierto

> Con el micrófono cableado del 25/09 este modo pasa a ser viable de verdad: el
> Bluetooth entregaba audio de calidad teléfono, que es lo peor para detectar
> un nombre al principio de la frase.

**No hay botón ni tecla: se llama al oficial por su nombre.** Eso es lo que
distingue una orden de una charla — si la frase no empieza llamando a alguien,
se descarta sin ejecutar nada.

⚠️ **Se paga por cada frase que escuche.** Desde el 25/09 no hay backend
local, así que este modo cobra todo lo que oiga. **Por eso la compuerta
recomendada es el botón/hover**, que hace pagar sólo lo dicho a propósito.
Usar este modo para probar, no para dejarlo abierto.

1. `MODO_ESCUCHA = "activa"`
2. Correr `fase2` y hablar normal, sin tocar nada

| Decís | Tiene que pasar |
|---|---|
| "computadora, alerta roja" | ejecuta, contesta Zheva |
| "artillero, fuego" | ejecuta, contesta Korak |
| "timonel, media máquina" | ejecuta, contesta T'Lara |
| "Korak" (y nada más) | contesta *"¿Sí, capitán?"*, **no ejecuta nada** |
| "alerta roja" (sin llamar a nadie) | **se ignora** — lo dice en consola |
| Una charla cualquiera | **se ignora** |

- [ ] ⬜ engancha bien · ⬜ se come el nombre · ⬜ corta antes de que termines
- [ ] ¿Se ejecutó algo hablando de otra cosa? *(si pasa, anotá la frase)*
- [ ] **El eco:** mientras habla un oficial el micrófono se silencia solo.
      ¿Se escuchó a sí mismo alguna vez?
- [ ] Si agarra ruido de fondo: subir `UMBRAL_VOZ`. Si se come el principio:
      bajarlo, o subir `PRE_ROLL`. El RMS que mide `probar_microfono.py` con la
      sala en silencio es el piso: `UMBRAL_VOZ` tiene que quedar por encima

#### 25c · Modo `"web"` — el micrófono lo maneja la página

**Por qué existe, y no es comodidad:** pidiendo `echoCancellation` en
`getUserMedia`, **el browser cancela su propia salida de la entrada**. Como la
voz de los oficiales sale por esa misma página, el eco se resuelve de raíz — y
podés **hablarle encima** a un oficial mientras habla, cosa que con el parche
de "silenciar el micrófono N segundos" era imposible. De yapa vienen supresión
de ruido y control de ganancia.

La detección de voz es la idea de **hark** (el proyecto que pasó Pato): medir
el volumen cada tanto y disparar al cruzar un umbral. Va escrita a mano dentro
de la página, no como dependencia, para que funcione sin internet.

**Pasos:**
1. `MODO_ESCUCHA = "web"` en `fase2_voice_commands.py`
2. Correr `fase2` y abrir el panel
3. El browser va a **pedir permiso para el micrófono** — dale que sí. Es por
   única vez, y no hace falta HTTPS porque `127.0.0.1` cuenta como origen
   seguro
4. Abajo tiene que decir algo como `🎙 escuchando · 48 kHz · eco cancelado`
5. Hablá normal, llamando a un oficial: *"computadora, alerta roja"*

- [ ] ⬜ pide permiso y engancha · ⬜ no pide nada · ⬜ pide y falla
- [ ] ¿Qué dice la línea de estado del micrófono? ______
- [ ] **La prueba que importa:** dale una orden y, **mientras el oficial
      contesta**, dale otra encima. ¿La escucha? *(con el modo `activa` esto es
      imposible por diseño)*
- [ ] ¿Sigue capturando con la pestaña **de fondo**, con el juego al frente?
      **Es lo que hay que confirmar sí o sí** — si el browser la congela, este
      modo no sirve para jugar
- [ ] El umbral de voz se ajusta en `VAD.umbral` dentro de `panel_web.py`

> **Comparado con `"activa"`:** hace lo mismo, pero el micrófono vive en el
> browser. Si la pestaña de fondo no captura bien, quedate con `"activa"`, que
> captura desde Python y no depende de eso.

### 26. Órdenes sin nombrar al oficial

`EXIGIR_NOMBRE_DE_OFICIAL = False` en `fase2_voice_commands.py` permite decir
`alerta roja` en vez de `computadora, alerta roja`.

**Qué se pierde, exactamente:** el nombre no decide quién contesta —eso ya sale
del comando— así que lo único que aporta es **ser el filtro** que separa una
orden de una charla. Sin él, el filtro pasa a ser el **parser estricto**: la
frase tiene que **SER** un comando, no contenerlo. Por eso `alerta roja`
ejecuta y *"la alerta roja del tablero del auto"* no.

**Lo que igual queda expuesto, y hay que medirlo hablando de verdad:** una
frase que **casualmente sea exactamente** un comando. `parar`, `fuego` y
`mitad` son palabras comunes y sueltas alcanzan.

**Pasos, con `MODO_ESCUCHA` en `"activa"` o `"web"`:**
1. Con `EXIGIR_NOMBRE_DE_OFICIAL = True`, confirmá que `alerta roja` suelta
   **se ignora** (dice *"no llama a nadie"*)
2. Pasalo a `False` y repetí: ahora tiene que ejecutar
3. Decí frases que **mencionen** comandos sin serlo: *"che, dale fuego a la
   parrilla"*, *"hay que parar un poco"*, *"el enemigo más cercano está lejos"*
   → las tres tienen que decir *"no es un comando"*
4. **La prueba de verdad:** dejalo en `False` y **tené una conversación normal
   de 5 minutos** al lado del micrófono, con el juego abierto. Anotá **cada
   vez** que ejecute algo sin que fuera una orden
5. Probá lenguaje libre sin nombre: *"che, dale una vuelta alrededor de esa
   nave"* → **se ignora a propósito**. Sin nombre no se consulta al LLM, porque
   interpretar libremente algo que quizá ni sea una orden es justo lo riesgoso

- [ ] Falsos positivos en 5 minutos de charla: ______ *(y cuáles)*
- [ ] ¿Se extraña tener que decir el nombre, o se agradece?
- [ ] ¿Vale la pena el modo mixto? *(sin nombre para las órdenes cortas, con
      nombre cuando querés lenguaje libre)*

> **Recomendación:** empezar en `True` y pasar a `False` sólo después del paso
> 4. En medio de un combate, un falso positivo te acelera la nave o te hace
> disparar.

### 27. Varias órdenes en una sola frase

**Qué se puede decir ahora:** *"alerta roja y media máquina y disparen"*, y se
ejecutan las tres en orden. Funciona por texto y por voz, con y sin nombrar
oficial.

**Pasos, por texto** (`fase1_text_commands.py`, es más rápido de probar):

| Escribís | Tiene que hacer |
|---|---|
| `alerta roja y media maquina y disparen` | las 3, en ese orden |
| `objetivo mas cercano y seguir a esa nave y disparar` | selecciona, vira, dispara |
| `alerta roja, escudos al maximo` | también con coma |
| `camuflaje y despues escaneo profundo` | "y después" también corta |
| `alerta roja y hace algo raro` | **no ejecuta NADA** y dice cuál pedazo falló |
| `alerta roja y disparar y camuflaje y orbitar y parar y alto total` | rechaza: son 6, el tope es 5 |

- [ ] ¿Se ejecutan **en el orden** que las dijiste?
- [ ] ¿Contesta **un solo** oficial, el de la última orden?
- [ ] ¿Se nota que enfoca la ventana **una sola vez**? *(una cadena de 3 tendría
      que tardar bastante menos que 3 órdenes sueltas)*
- [ ] En el caso que falla: ¿confirmás que **no pasó nada** en el juego?

**Después, por voz:** lo mismo, y además probá encadenado en lenguaje libre
para que entre el LLM — *"computadora, poné alerta roja y acelerá a la mitad"*.
El LLM ahora puede devolver varias funciones de una sola frase.

- [ ] ¿El LLM devuelve las dos, o sigue quedándose con una?
- [ ] Anotá el `[LLM: Xs]`: una cadena no debería costar más que una orden suelta

### 28. Revisión visual del LCARS, jugando de verdad

**Por qué separada de la #23:** la #23 prueba que el panel *funciona*. Ésta
prueba que **se banca una sesión de juego real al lado**, que es otra cosa. No
hay que dar órdenes nuevas ni probar comandos: hay que **jugar 15 minutos** con
el panel abierto y anotar lo que molesta.

**Preparación:** juego y panel acomodados como los vas a usar de verdad.
Anotá primero el tamaño: juego ______ × ______ · panel ______ × ______.

**Lo que hay que juzgar, en orden de lo que más dudo:**

1. **Las luces que titilan.** Están al lado del juego, en visión periférica,
   moviéndose todo el tiempo.
   - [ ] ⬜ dan vida · ⬜ distraen · ⬜ se vuelven invisibles a los 2 minutos
   - [ ] Si distraen: ¿menos luces, más lentas, o directamente quietas?

2. **El cambio de color de acento.** Cada oficial pinta toda la interfaz de su
   división.
   - [ ] ⬜ se entiende y queda bien · ⬜ demasiado sutil, no se nota ·
         ⬜ demasiado brusco, molesta
   - [ ] ¿Se puede saber **quién contestó sin leer**, sólo por el color?

3. **La nave.** Quedó como esquema técnico, no silueta.
   - [ ] ⬜ bien · ⬜ chica, no se aprecia · ⬜ mucho detalle, se empasta
   - [ ] ¿Sirve de algo mirarla, o es puro adorno? *(hoy es adorno: no
         refleja nada real de la nave)*

4. **Negro sobre negro.** El juego es oscuro y el LCARS también.
   - [ ] ¿Se distinguen las dos zonas, o se funden?
   - [ ] ¿Hace falta un borde o un separador entre las dos?

5. **Las cuatro lecturas** (velocidad, tecla, orden, modo).
   - [ ] ¿Las mirás alguna vez jugando, o son ruido?
   - [ ] ¿Cuál sacarías? ¿Cuál falta?

6. **El retrato.**
   - [ ] ¿Se queda el del último oficial para siempre, y eso está bien, o
         debería apagarse después de un rato?

7. **El hover** (lo único con riesgo funcional acá).
   - [ ] Falsos arranques por cruzar el botón: ______ en 15 minutos
   - [ ] ¿Alguna vez te cortó una frase al salirte sin querer?

**Al final, la pregunta que decide:** ¿lo dejarías abierto mientras jugás, o lo
abrirías sólo para mostrarlo? Si es lo segundo, algo del diseño está de más.

### 29. Spike del Agents SDK: ¿la charla se vuelve fluida?

> **Reemplazada por #32 (12/11):** el spike se integró a todo el proyecto y
> `fase3_agents_spike.py` pasó a ser `fase3_agente_voz.py`. Lo de abajo queda
> como registro del Paso 0; las mediciones van en #32.

**Qué es un spike:** lo mínimo para contestar preguntas, no una implementación.
Si al terminar sabemos las respuestas, salió bien aunque se tire el código.

**Qué tiene que hacer, y nada más:** decir *"alerta roja"* por voz y que la
tecla llegue al juego, pasando por el agente. **Una sola tool.** Sin oficiales,
sin panel, sin encadenado.

#### Paso 0 · Leer antes de escribir (bloqueante) — CERRADO el 26/10

Su ejemplo es Node/TS y nuestra inyección de teclas **tiene que ser Python**.
Contestado leyendo la doc oficial del SDK (detalle en ROADMAP Sesión #4):

- [x] ¿El SDK de **Python** (`openai-agents`) expone lo mismo que el de JS? →
      **Sí**: `RealtimeAgent` + `RealtimeRunner`, con tools, handoffs,
      `instructions` y hooks. **Diferencia clave:** la sesión corre por
      **WebSocket server-side**; no hay transporte WebRTC de browser (eso es
      solo el SDK de TS).
- [x] `gpt-live-1`: ¿qué es, y anda desde Python? → hoy es **`gpt-realtime`**
      (recomendado `gpt-realtime-2.1`). Anda desde Python (es el `model_name`).
- [x] ¿Hace falta WebRTC desde el browser, o el SDK toma audio del server? →
      **Lo tomamos nosotros del server**: capturamos el micro con `sounddevice`
      y lo pasamos con `session.send_audio()`. El browser queda fuera del audio.
- [x] **Precio por minuto de audio** (entrada y salida): no hay tarifa por
      minuto oficial, es por token. `gpt-realtime-2.1`: in **$32/M tok**, out
      **$64/M**; el **mini** $10 / $20. All-in estimado **$0.04–0.10/min**
      (flagship) → ~$3.6–6/hora con micro abierto; el mini ~1/3. *(De blogs
      secundarios; confirmar contra la página oficial de OpenAI.)*
      *(es el número que decide micrófono abierto vs. wake word)*

> El SDK de Python **sí da** → NO hace falta el server Node de Pato. La única
> "pérdida" frente a su ejemplo es WebRTC/browser, que no necesitamos. La
> Opción 2 (browser + SDK de TS + servicio Python de teclas) queda anotada en
> WISHLIST §5.9 como alternativa, no descartada.

#### Paso 1 · El circuito mínimo — ESCRITO, falta correrlo en la Windows

**Ya está el spike: `scripts/fase3_agents_spike.py`** (opción 1, Python
server-side). Lo que hace:

1. Una tool `alerta_roja`, sin argumentos.
2. La tool llama a `ejecutar_accion({"action":"key","key":"r"})` — la misma
   capa de teclas de la Fase 1.
3. El mismo `call_id` + `response.create`: **los maneja el SDK solo** (por eso
   usamos el SDK y no la Realtime API cruda). Ya no es código nuestro.

Validado en la Mac con mocks: `python scripts/fase3_agents_spike.py --self-test`
(el módulo arma y la tool dispara la tecla por el mock). **Falta correrlo en la
Windows** (consola como Administrador):

```
pip install "openai-agents" sounddevice numpy
python scripts/fase3_agents_spike.py
```

Al instalar, verificar dos cosas que la doc no fijaba (marcadas en el script):
el import exacto del decorador de tools, y el nombre del campo del evento
`audio` de salida.

- [ ] ⬜ la tecla llega al juego · ⬜ el turno queda colgado · ⬜ no llega

#### Paso 2 · Medir la fluidez, que es lo que se quiere saber

Esto es lo que **no** sabemos y es el motivo del spike:

| Qué probar | Cómo | Resultado |
|---|---|---|
| **Seguimiento** | "alerta roja" y después **"y ahora apagala"** — ¿entiende el "la"? | ⬜ sí ⬜ no |
| **Repregunta** | decir sólo "velocidad" — ¿pregunta cuál, o adivina? | ⬜ pregunta ⬜ adivina |
| **Interrupción** | hablarle encima mientras contesta | ⬜ se calla ⬜ sigue |
| **Encadenado** | "alerta roja y disparen" en un turno | ⬜ 2 tools ⬜ 1 ⬜ 0 |
| **Se banca el combate** | dar 5-6 órdenes con la nave en movimiento | ⬜ va bien ⬜ se siente lento ⬜ inusable |
| **Costo real** | 5 minutos con el micrófono abierto | US$ ______ |

> **Sin cronómetro.** No hace falta el número: si hay que esperar a que
> conteste en medio de un combate, se nota sin medirlo. Lo que importa es la
> respuesta de la última fila.

#### Paso 3 · Comparar con lo que ya tenemos

- [ ] ¿La charla se siente **más fluida** que con el parser + LLM de hoy?
- [ ] Si además de más caro se siente **más lento**, ¿la fluidez lo compensa?
- [ ] ¿Qué se pierde? *(el parser local gratis, y andar sin internet)*

#### Cuándo abortar

- Si el SDK de Python no soporta el circuito → volver al server Node
- Si hay que **esperar** a que conteste en medio de un combate → inusable, por
  fluido que suene
- Si el costo por hora de juego no cierra → hace falta el wake word local
      delante, y eso cambia el diseño

### ~~30. Mouse: calibrar y probar rumbo + botones del MFD~~ — DESCARTADO 30/10

**Decisión (30/10):** se descarta navegar la nave con el mouse (rumbo por click,
Intercept/Yellow por botón). Mirando el juego de verdad: **no hay botón
Intercept** (lo cubre Follow, tecla `*`), y los botones útiles del Helm MFD
(Follow, Orbit, Erratic, Emergency Stop) **ya tienen tecla** en el parser. Nos
manejamos **por objetivos** (follow, ciclar enemigos, memoria de targets), todo
teclado. Se borró `calibrar_mouse.py` y toda la geometría de rumbo.

**Yellow Alert:** no es botón, pero el juego deja asignarle tecla (hoy no la
tiene). Queda como comando de teclado pendiente de que le asignes una:
- [ ] Asignarle una tecla a Yellow Alert en el menú del juego.
- [ ] Ponerla en `TECLA_YELLOW_ALERT` (`fase1_text_commands.py`).
- [ ] "alerta amarilla" → ⬜ sube escudos sin armar · ⬜ no pasa nada

### 31. UI web + modo siempre-escuchando (`web`)

**Qué es:** se vuelve al panel web LCARS (`panel_web.py`) como interfaz: HUD con
el oficial que contesta, su frase y el comando. `MODO_ESCUCHA = "web"` (mic
siempre abierto, lo maneja la página con cancelación de eco). STT en OpenAI; el
silencio lo controla el jugador.

- [ ] `python scripts/fase2_voice_commands.py` arranca y muestra la URL.
- [ ] http://127.0.0.1:8765 abre el HUD y el browser pide permiso de micrófono.
- [ ] Hablando con nombre de oficial ("computadora, alerta roja") ejecuta.
- [ ] ⬜ no se transcribe a sí mismo (voz del oficial) · si pasa, ajustar
      `MARGEN_ANTI_ECO`.
- [ ] Las teclas llegan al juego aunque el foco lo tenga el browser (DxWnd en
      ventana, no pantalla completa real).

### 32. La tripulación con el Agents SDK — 🔴 foco de la próxima sesión

**Qué es:** el pedido de Pato (Sesión #3) integrado a todo el proyecto, no sólo
el spike de #29 (que esta prueba reemplaza):

- **Voz** (`scripts/fase3_agente_voz.py`, o `MODO_ESCUCHA = "agente"` en
  fase2): sesión Realtime con **un agente por oficial**. La Computadora tiene
  todas las tools; nombrar a un oficial es un **handoff** a su agente, que sólo
  tiene las suyas. La tecla la sigue apretando `ejecutar_accion`.
- **Compuerta local (Vosk):** el micrófono está siempre abierto, pero a OpenAI
  **sólo sale audio cuando la PC escucha el nombre de un oficial**. La charla
  del puente no gasta tokens. Probado en la Mac con frases sintetizadas: abrió
  con las 4 órdenes con rol y con ninguna de las 3 charlas.
- **Texto** (fase1/fase2): el fallback del parser ahora es un `Agent` del SDK
  con las mismas tools. El parser de reglas sigue primero.
- **Guardas:** tope de 5 teclas cada 4 s, y la sesión se corta sola al pasar
  `MAX_USD_POR_SESION` (US$ 2, estimado con los eventos `usage`).

**Por qué importa:** es el gate del ROADMAP ("Integración del Agents SDK"): si
no se siente fluido en combate, se para acá y se le lleva a Pato lo medido.

#### Paso 0 · Instalar y self-test (5 min, sin juego)

```
pip install openai-agents vosk sounddevice numpy
```

Bajar `vosk-model-small-es-0.42` de https://alphacephei.com/vosk/models y
descomprimirlo en `models/` (raíz del proyecto, queda fuera de git).

```
python scripts/fase3_agente_voz.py --self-test
```

- [ ] Da **TODO OK** en la Windows (valida el SDK con Python 3.14, sin red y
      sin apretar teclas). Si algo falla, anotar la línea y parar acá.

Para ver el prompt exacto que recibe OpenAI (instrucciones de cada agente,
palabras ambiguas y todas las frases de cada comando):

```
python scripts/fase3_agente_voz.py --mostrar-prompt > prompt.txt
```

#### Paso 1 · Calibrar la compuerta sin gastar (10 min, sin juego)

```
python scripts/fase3_agente_voz.py --solo-compuerta
```

No abre sesión: sólo imprime `[compuerta] abre (...)` cada vez que hubiera
mandado audio.

- [ ] "computadora, alerta roja" · "artillero, fuego" · "timonel, media
      máquina" · "ciencias, escaneo profundo" → abren las 4: ⬜ sí ⬜ ___ de 4
- [ ] 2 minutos de charla normal / video de YouTube de fondo → aperturas: ____
- [ ] **"Korak", "Zheva", "T'Lara" no abren**: no están en el vocabulario de
      Vosk. Llamarlos por rol (artillero, defensa, timonel). Confirmar.
- [ ] Si no abre nunca: probar `--dispositivo N` (ver `probar_microfono.py`) o
      bajar `UMBRAL_VOZ`. Si abre con charla: anotar con qué palabra.

> **04/12 — grabaciones revisadas (20 órdenes):** el audio llega entero, con
> la orden completa y el nombre adentro del pre-roll. Lo único que falló fue
> una compuerta que el ruido del combate dejó abierta 12 s, cortando la
> orden siguiente. Se subió `UMBRAL_VOZ` a 0.04 (el ruido llegaba a 0.036) y
> se bajó `MAX_ABIERTA_SEG` a 6 s. Repetir: órdenes seguidas en combate,
> mirar `grabaciones\registro.txt` y que ningún archivo dure más de ~8 s.
> Segunda vuelta (17:32): el tope funcionó, ninguna orden pisada; en 3 de 20
> el nombre caía al borde del pre-roll, así que `PRE_ROLL_SEG` pasó a 2.0 s.
> Tercera vuelta (17:54, mic más bajo): la voz llegaba a 0.05-0.09 y el umbral
> fijo de 0.04 cerraba en la pausa después de "computadora" (9 de 31 cortadas
> a los 3.2 s). Ahora el umbral es 3× el ruido medido, y la compuerta no
> cierra por silencio antes de 2.5 s. La consola avisa `muda` (habla el
> oficial: lo que digas se pierde) y `lista` (ya se puede hablar).
>
> **11/12 — análisis de las 63 grabaciones del 04/12:** la Windows quedó en
> `12ce936`, así que **el umbral relativo al ruido nunca se probó** (`git
> pull` antes de arrancar). Dos fallas, una por posición del mic:
> - **Mic cerca (17:41-17:43): saturaba.** La voz pegaba contra un techo de
>   ~0.5 (limitador de Windows, no el máximo digital) y el ruido de 0.02-0.05
>   tenía la compuerta abierta hasta el tope de 8 s.
> - **Mic lejos (17:54-17:59): "computadora" y nada más.** 9 archivos de 3.2 s
>   justos (pre-roll + cola): abría con el nombre y cerraba enseguida porque
>   la orden quedaba debajo del umbral fijo de 0.04.
>
> **Ahora la consola lo dice sola**, al cerrar cada apertura: una línea
> `[mic]` con duración, pico, voz sobre el umbral y el umbral, más
> `!! SATURA` (100 ms o más sobre 0.25 de RMS) o `!! ... casi no hubo voz
> sobre el umbral` (la orden se pudo perder). `grabaciones\registro.txt`
> guarda esos campos, el motivo de cierre, y una línea `texto=` con lo que
> transcribió OpenAI para esa apertura: ya no hace falta escuchar los wav para
> saber si falló el corte o la interpretación.

- [ ] Ubicar el mic donde no aparezca `SATURA` ni `casi no hubo voz`, con el
      juego sonando. Distancia/ganancia que quedó: ______
- [ ] 20 órdenes seguidas en combate. En `registro.txt`: ¿alguna `VOZ_BAJA`
      o `SATURA`? ____ · ¿alguna con `texto=` vacío o sin la orden? ____

#### Paso 2 · El circuito completo (juego abierto)

```
python scripts/fase3_agente_voz.py
```

- [ ] Al arrancar (o en la primera orden) la consola dice `[ventana] juego:
      'Starfleet Command' (starfleet.exe, por proceso)`. Si dice `por palabra
      clave` o nombra otra ventana, la tecla no va al juego. 11/12: antes
      elegía y cacheaba la ventana de DxWnd, que venía al frente en cada orden.

| Orden | Esperado | Resultado |
|---|---|---|
| "computadora, alerta roja" | tecla `r`, contesta Zheva | ⬜ ok ⬜ falla |
| "artillero, fuego" | `[handoff] computadora -> armas`, tecla `z` | ⬜ ok ⬜ falla |
| (ya con Korak) "media máquina" | devuelve a la computadora y acelera | ⬜ ok ⬜ falla |
| "computadora, alerta roja y media máquina" | `r` y después la velocidad, en orden | ⬜ ok ⬜ falla |
| "computadora, ubicar enemigo" (11/12) | `r`, `u`, 8× `s`, `` ` ``, `*`: alerta roja, overload, toda máquina, enemigo más cercano y lo sigue | ⬜ ok ⬜ falla |
| "computadora, repetir fuego" (11/12) | `z` cada 2 s, 10 veces; la consola cuenta `[repetir] n/10`. Otras órdenes andan mientras tanto | ⬜ ok ⬜ falla |
| "computadora, alto el fuego" durante la repetición | `[repetir] cortado`, no dispara más | ⬜ ok ⬜ falla |
| "computadora, preparar combate" (14/12), sin enemigos en el mapa | `r`, `k`, `u`, 4× `s`: alerta roja, escudos, overload, media máquina; no selecciona nada | ⬜ ok ⬜ falla |
| "computadora, fijar objetivo" cuando aparecen | `` ` ``, `*`, `u`: enemigo más cercano, lo sigue, overload | ⬜ ok ⬜ falla |
| "computadora, fuego al siguiente" con varias naves | `y`, `*`, `u`, `z`: siguiente enemigo, lo sigue, overload y dispara | ⬜ ok ⬜ falla |
| "computadora, a la carga" (15/12) | `r`, `u`, `` ` ``, `*`, 8× `s`, después `[repetir] 1/10`...: carga y deja el fuego continuo | ⬜ ok ⬜ falla |
| "computadora, ataque relámpago" durante el fuego continuo | corta la repetición, `u`, `Shift+Z`, `m`, 8× `s` | ⬜ ok ⬜ falla |
| "computadora, protección total" | `f`, `v`, `c`, numpad 8 (¿refuerza el escudo de adelante?) | ⬜ ok ⬜ falla |
| "computadora, misil entrante" con un misil en el mapa | espacio, `v`, `w`: apunta al misil, defensa puntual, señuelo | ⬜ ok ⬜ falla |
| "computadora, shuttle suicida" | `` ` ``, `q` | ⬜ ok ⬜ falla |
| "computadora, emboscada" | `x`, `m`, `u`: se camufla, suelta mina, overload (corta el fuego continuo) | ⬜ ok ⬜ falla |
| "computadora, reconocimiento" | `i`, `p`: escaneo profundo y sonda | ⬜ ok ⬜ falla |
| "computadora, suelten una mina" / "mina nuclear" (romulanos) | `m` / `Shift+M` | ⬜ ok ⬜ falla |
| "computadora, máquina" | pregunta cuál, no adivina | ⬜ pregunta ⬜ adivina |
| charla sin nombre | no abre la compuerta, no gasta | ⬜ ok ⬜ falla |
| la voz del oficial | no reabre la compuerta (anti-eco) | ⬜ ok ⬜ falla |

#### Paso 3 · ¿Se banca el combate?

- [ ] 5-6 órdenes seguidas con la nave en movimiento: ⬜ va bien ⬜ se siente
      lento ⬜ inusable
- [ ] Comparado con `MODO_ESCUCHA = "web"` (parser + STT): ⬜ más fluido
      ⬜ igual ⬜ peor

#### Paso 4 · Costo real

- [ ] 10 minutos jugando. El `[gasto]` de la consola al final: US$ ______
- [ ] El mismo rato en el dashboard de uso de OpenAI: US$ ______ (si difiere
      mucho, corregir `PRECIOS` en el script)
- [ ] Opcional: repetir con `MODELO = "gpt-realtime-2.1-mini"`: US$ ______ ·
      ⬜ entiende igual ⬜ peor

#### Paso 5 · Fallback de texto por el agente

`python scripts/fase1_text_commands.py` y escribir algo que el parser no
reconoce: *"poné la alarma y tirale con todo"*.

- [ ] Ejecuta alerta roja + alpha strike (o lo que corresponda) ⬜ ok ⬜ falla

#### Paso 6 · Opcional: voz propia del agente (con auriculares)

`VOZ_AGENTE = "realtime"` y `AURICULARES = True`.

- [ ] ⬜ suena mejor que los wav ⬜ peor · ¿le hablás encima y se calla?
      ⬜ sí ⬜ no

#### Cuándo abortar

- Si en combate **hay que esperar** a que el agente conteste → volver a
  `"web"` y llevarle a Pato el resultado medido.
- Si el costo por hora no cierra ni con la compuerta → probar el mini; si
  tampoco, el agente queda sólo como fallback de texto.

---

## 🟢 Prioridad BAJA — exploratorio, para cuando haya tiempo

### 11. ¿Se pueden asignar hotkeys a Yellow Alert e Intercept Target?

En **Options → Hotkeys** del juego, fijarse si aparecen como asignables.

- [ ] Yellow Alert: ⬜ se puede · ⬜ no aparece
- [ ] Intercept Target: ⬜ se puede · ⬜ no aparece
- [x] **Overload** de armas: se pudo asignar (13/11). Quedó `U` = Overload e
      `Insert` = Normal.
- [x] **Resuelto (13/11):** la `U` sola sobrecarga y no toca la selección
      múltiple. Apretar antes `1` (grupo de armas vacío) deseleccionaba todo y
      se iba el panel: se sacó ese paso (`GRUPO_TODAS_LAS_ARMAS = None`).
- [ ] *«computadora, sin sobrecarga»* (`Insert`) → ⬜ vuelven a NORMAL

> Si se pueden, salen de `NO_SOPORTADO` y pasan a ser comandos normales.
> Intercept Target sería **"andá hacia esa nave"** de verdad.

### 12. ¿Hace falta que el juego tenga el foco?

Probar mandar un comando con el juego **de fondo** (consola al frente).

- [ ] **Resultado:** ⬜ funciona sin foco · ⬜ necesita foco sí o sí
- Notas:

### ~~14. F12 no colisiona con el juego~~

- [x] **RESOLVED in practice (17/09):** ~8 voice commands in a row holding
      F12, with no odd effect in the game.

---

## Resumen de la sesión

- **Fecha:**
- **Pruebas completadas:** ____ / 29 (+ 4b)
- **Hallazgos principales:**
- **Qué romper/arreglar primero la próxima vez:**
