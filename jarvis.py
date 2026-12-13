import os
import sys
import time
import json
import queue
import subprocess
import datetime
import numpy as np
import sounddevice as sd

CARPETA = os.path.dirname(os.path.abspath(__file__))
CANCION = "spotify:track:39shmbIHICJ2Wxnk1fPSdz"
PLAYLIST = os.environ.get("JARVIS_PLAYLIST", "spotify:playlist:3U1eN8HEPPDJ8JBNxl8G14")
UMBRAL = float(os.environ.get("JARVIS_UMBRAL", "0.51"))
VOLUMEN_MUSICA = 80
VOZ_MAC = os.environ.get("JARVIS_VOZ", "Juan")
VOLUMEN_FONDO = int(os.environ.get("JARVIS_FONDO", "70"))
SR = 44100
BLOQUE = 1024
SEPARACION_MIN = 0.12
SEPARACION_MAX = 0.9

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def osa(script):
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return r.stdout.strip()


def spotify_sonando():
    if osa('application "Spotify" is running') != "true":
        return False
    return osa('tell application "Spotify" to player state as string') == "playing"


def saludo():
    ahora = datetime.datetime.now()
    h = ahora.hour
    parte = "Buenos días" if h < 12 else "Buenas tardes" if h < 19 else "Buenas noches"
    fecha = f"{DIAS[ahora.weekday()]} {ahora.day} de {MESES[ahora.month - 1]}"
    hora = ahora.strftime("%H:%M")
    ruta = os.path.join(CARPETA, "resumen.txt")
    resumen = open(ruta, encoding="utf-8").read().strip() if os.path.exists(ruta) else ""
    return f"{parte}, señor. Bienvenido a casa. Hoy es {fecha} y son las {hora}. {resumen}"


def hablar(texto):
    clave = os.environ.get("ELEVENLABS_API_KEY")
    voz = os.environ.get("ELEVENLABS_VOICE_ID")
    if clave and voz:
        datos = json.dumps({"text": texto, "model_id": "eleven_multilingual_v2"})
        mp3 = os.path.join(CARPETA, "saludo.mp3")
        for intento in range(2):
            r = subprocess.run(
                ["curl", "-sS", "--max-time", "30", "-o", mp3, "-w", "%{http_code}",
                 "-X", "POST", f"https://api.elevenlabs.io/v1/text-to-speech/{voz}",
                 "-H", f"xi-api-key: {clave}", "-H", "Content-Type: application/json",
                 "-H", "Accept: audio/mpeg", "-d", datos],
                capture_output=True, text=True,
            )
            if r.stdout.strip() == "200":
                subprocess.run(["afplay", "-v", "0.9", mp3])
                return
            print(f"ElevenLabs falló (intento {intento + 1}: {r.stdout.strip() or r.stderr.strip()})")
            time.sleep(1)
        print("Uso la voz de la Mac")
    subprocess.run(["say", "-v", VOZ_MAC, texto])


def musica():
    osa(f"set volume output volume {VOLUMEN_MUSICA}")
    osa(f'tell application "Spotify" to set sound volume to {VOLUMEN_FONDO}')
    if PLAYLIST:
        osa('tell application "Spotify" to set shuffling to false')
        osa(f'tell application "Spotify" to play track "{CANCION}" in context "{PLAYLIST}"')
    else:
        osa(f'tell application "Spotify" to play track "{CANCION}"')
    time.sleep(2.5)


def subir_musica():
    for v in range(VOLUMEN_FONDO, 101, 5):
        osa(f'tell application "Spotify" to set sound volume to {v}')
        time.sleep(0.08)


def activar():
    print("👏👏 ¡Ya llegó papi!")
    texto = saludo()
    musica()
    hablar(texto)
    subir_musica()


def calibrar():
    print("Calibrando 10 s: quédate callado 5 s y luego aplaude fuerte...")
    picos = []
    with sd.InputStream(channels=1, samplerate=SR, blocksize=BLOQUE) as s:
        fin = time.time() + 10
        while time.time() < fin:
            datos, _ = s.read(BLOQUE)
            picos.append(float(np.max(np.abs(datos))))
    ruido = np.percentile(picos, 50)
    aplauso = max(picos)
    sugerido = round(ruido + (aplauso - ruido) * 0.5, 2)
    print(f"Ruido: {ruido:.3f} | Aplauso más fuerte: {aplauso:.3f} | Umbral sugerido: {sugerido}")
    print(f"Úsalo así: JARVIS_UMBRAL={sugerido} python3 jarvis.py")


def escuchar():
    q = queue.Queue()

    def cb(datos, frames, t, status):
        q.put(float(np.max(np.abs(datos))))

    print(f"Jarvis escuchando (umbral {UMBRAL}). Aplaude 2 veces. Ctrl+C para salir.")
    ultimo = 0.0
    arriba = False
    with sd.InputStream(channels=1, samplerate=SR, blocksize=BLOQUE, callback=cb):
        while True:
            pico = q.get()
            ahora = time.time()
            if pico > UMBRAL and not arriba:
                arriba = True
                dif = ahora - ultimo
                if SEPARACION_MIN < dif < SEPARACION_MAX:
                    if not spotify_sonando():
                        activar()
                        with q.mutex:
                            q.queue.clear()
                    ultimo = 0.0
                else:
                    ultimo = ahora
            elif pico < UMBRAL * 0.5:
                arriba = False


if __name__ == "__main__":
    if "--calibrar" in sys.argv:
        calibrar()
    elif "--probar" in sys.argv:
        activar()
    else:
        escuchar()
