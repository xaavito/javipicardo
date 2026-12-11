"""
Guarda en disco el audio tal cual sale hacia OpenAI, para escucharlo despues.

Sirve para diagnosticar ordenes que no se toman: si el WAV guardado empieza o
termina cortado, el problema es el corte (VAD del browser o compuerta), no la
transcripcion. Cada envio queda en `grabaciones/` con fecha y modo en el
nombre, y `grabaciones/registro.txt` junta duracion y lo que se transcribio.

En modo agente, cada apertura de la compuerta deja en registro.txt una linea
con nivel, umbral y motivo de cierre, y una linea `texto=` por cada
transcripcion que devolvio OpenAI para esa apertura (puede haber 0, 1 o 2).

No hace falta ffmpeg: lo que se manda ya es WAV (modo web) o PCM16 crudo
(modo agente), y se escribe con soundfile / wave.
"""

import datetime
import os
import wave

import config

GUARDAR_AUDIO_ENVIADO = True
CARPETA = os.path.join(config.RAIZ, "grabaciones")

# Saturacion. 04/12: con el mic cerca la voz pegaba contra un techo de ~0.5
# (limitador de Windows, no el maximo digital), con 5-77 bloques de 20 ms
# sobre 0.25 de RMS por orden; a distancia normal, 0-4.
NIVEL_FUERTE = 0.25
BLOQUES_FUERTES_SATURA = 5
RECORTE_DIGITAL = 0.99


def _ruta(modo, momento=None):
    os.makedirs(CARPETA, exist_ok=True)
    momento = datetime.datetime.fromtimestamp(momento) if momento else \
        datetime.datetime.now()
    marca = momento.strftime("%Y%m%d-%H%M%S-%f")[:-3]
    return os.path.join(CARPETA, f"{marca}_{modo}.wav")


def _escribir_registro(linea):
    with open(os.path.join(CARPETA, "registro.txt"), "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def _registrar(ruta, segundos, texto):
    _escribir_registro(f"{os.path.basename(ruta)}\t{segundos:.2f}s\t{texto}")


def guardar_wav(contenido, segundos, modo, texto=""):
    """Guarda los bytes de un WAV ya armado (lo mismo que se subio)."""
    if not GUARDAR_AUDIO_ENVIADO:
        return
    try:
        ruta = _ruta(modo)
        with open(ruta, "wb") as f:
            f.write(contenido)
        _registrar(ruta, segundos, texto)
    except Exception as e:
        # Que guardar nunca rompa la escucha
        print(f"  [!] No se pudo guardar el audio enviado: {e}")


def medir(pcm16, bloque=480):
    """Nivel de un audio PCM16 mono: pico (0-1), cuantos bloques suenan
    fuerte, cuantas muestras tocan el maximo digital, y si satura."""
    import numpy as np
    x = np.frombuffer(pcm16, dtype=np.int16).astype(np.float32) / 32768.0
    if not x.size:
        return {"pico": 0.0, "fuertes": 0, "recortes": 0, "satura": False}
    n = max(1, len(x) // bloque)
    rms = np.sqrt((x[:n * bloque].reshape(n, -1) ** 2).mean(axis=1)) \
        if len(x) >= bloque else np.array([np.sqrt((x ** 2).mean())])
    fuertes = int((rms >= NIVEL_FUERTE).sum())
    recortes = int((np.abs(x) >= RECORTE_DIGITAL).sum())
    return {"pico": float(np.abs(x).max()), "fuertes": fuertes,
            "recortes": recortes,
            "satura": fuertes >= BLOQUES_FUERTES_SATURA or recortes > 0}


def guardar_apertura(pcm16, sample_rate, inicio, modo, datos):
    """Guarda una apertura de la compuerta (PCM16 crudo) y su linea de
    registro. `datos` son los campos ya medidos (ver fase3)."""
    if not GUARDAR_AUDIO_ENVIADO:
        return
    try:
        ruta = _ruta(modo, inicio)
        with wave.open(ruta, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sample_rate)
            w.writeframes(pcm16)
        campos = [os.path.basename(ruta),
                  f"{len(pcm16) / 2 / sample_rate:.2f}s",
                  f"pico={datos['pico']:.2f}",
                  f"fuertes={datos['fuertes']}",
                  f"recortes={datos['recortes']}",
                  f"umbral={datos['umbral']:.3f}",
                  f"voz={datos['voz_seg']:.1f}s",
                  f"abre={datos['abre']}",
                  f"cierra={datos['cierra']}"]
        if datos["satura"]:
            campos.append("SATURA")
        if datos.get("voz_baja"):
            campos.append("VOZ_BAJA")
        _escribir_registro("\t".join(campos))
    except Exception as e:
        print(f"  [!] No se pudo guardar el audio enviado: {e}")


def registrar_texto(inicio, modo, texto):
    """Anota lo que transcribio OpenAI, ligado a la apertura que empezo en
    `inicio` (mismo nombre de archivo que guardar_apertura)."""
    if not GUARDAR_AUDIO_ENVIADO or inicio is None:
        return
    try:
        nombre = os.path.basename(_ruta(modo, inicio))
        _escribir_registro(f"{nombre}\ttexto={texto!r}")
    except Exception as e:
        print(f"  [!] No se pudo anotar la transcripcion: {e}")
