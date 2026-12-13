# Juanvis 🦾

Asistente de bienvenida para Mac inspirado en el estilo "mayordomo de IA" de las películas de superhéroes.

Aplaudes dos veces → una voz te saluda con la fecha, la hora y un resumen de tu día → arranca tu música en Spotify, primero de fondo y luego a todo volumen.

Proyecto personal, sin relación con Marvel ni con Spotify.

## Cómo funciona

- **Detección de aplausos:** escucha el micrófono y reconoce dos picos de sonido seguidos (en menos de 1 segundo).
- **Voz:** usa [ElevenLabs](https://elevenlabs.io) si tienes clave; si no, la voz del sistema de macOS (`say`).
- **Música:** controla la app de Spotify en la Mac con AppleScript. No se vuelve a activar mientras Spotify ya está sonando.
- **Resumen:** lee `resumen.txt` (ver `resumen.ejemplo.txt`).

## Requisitos

- macOS con la app de Spotify
- Python 3
- Permiso de micrófono para la Terminal y permiso para controlar Spotify (macOS los pide la primera vez)

```bash
pip3 install sounddevice numpy
cp resumen.ejemplo.txt resumen.txt
```

## Uso

```bash
python3 jarvis.py --probar     # lo activa sin aplaudir
python3 jarvis.py --calibrar   # mide tu ruido y tu aplauso, sugiere el umbral
python3 jarvis.py              # se queda escuchando
```

## Configuración (variables de entorno)

| Variable | Qué hace | Default |
|---|---|---|
| `JARVIS_UMBRAL` | Sensibilidad del aplauso (usa el que te da `--calibrar`) | `0.51` |
| `JARVIS_FONDO` | Volumen de Spotify mientras habla la voz (0–100) | `70` |
| `JARVIS_PLAYLIST` | Playlist que sigue después de la canción de entrada (`spotify:playlist:...`) | — |
| `JARVIS_VOZ` | Voz de macOS si no usas ElevenLabs | `Juan` |
| `ELEVENLABS_API_KEY` | Tu clave de ElevenLabs | — |
| `ELEVENLABS_VOICE_ID` | ID de la voz de ElevenLabs | — |

Nunca subas tus claves al repo: ponlas solo como variables de entorno.

## Extra: `leer_playlists.py`

Exporta tus playlists de Spotify y sus canciones (con géneros) a CSV, en modo solo lectura, usando la Web API. Necesita una app en el [dashboard de Spotify](https://developer.spotify.com/dashboard) con el redirect URI `http://127.0.0.1:8888/callback`:

```bash
pip3 install spotipy
export SPOTIFY_CLIENT_ID="..."
export SPOTIFY_CLIENT_SECRET="..."
python3 leer_playlists.py
```
