import os
import csv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

CARPETA = os.path.dirname(os.path.abspath(__file__))

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.environ["SPOTIFY_CLIENT_ID"],
    client_secret=os.environ["SPOTIFY_CLIENT_SECRET"],
    redirect_uri=os.environ.get("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8888/callback"),
    scope="playlist-read-private playlist-read-collaborative user-library-read",
    cache_path=os.path.join(CARPETA, ".spotify_cache"),
))

yo = sp.current_user()["id"]

playlists = []
res = sp.current_user_playlists(limit=50)
while res:
    playlists += res["items"]
    res = sp.next(res) if res["next"] else None

filas = []
artistas = set()
resumen = []
for p in playlists:
    if not p:
        continue
    propia = p["owner"]["id"] == yo
    total = 0
    res = sp.playlist_items(p["id"], limit=100)
    while res:
        for it in res["items"]:
            t = it.get("item") or it.get("track")
            if not isinstance(t, dict) or t.get("type", "track") != "track" or not t.get("uri"):
                if not filas and not total:
                    print("Formato raro en", p["name"], "->", list(it.keys()))
                continue
            total += 1
            ids = [a["id"] for a in t["artists"] if a.get("id")]
            artistas.update(ids)
            filas.append({
                "playlist": p["name"],
                "playlist_id": p["id"],
                "propia": propia,
                "cancion": t["name"],
                "artistas": ", ".join(a["name"] for a in t["artists"]),
                "artista_ids": "|".join(ids),
                "track_uri": t["uri"],
                "agregada": it.get("added_at", ""),
            })
        res = sp.next(res) if res["next"] else None
    resumen.append({"playlist": p["name"], "playlist_id": p["id"], "propia": propia, "canciones": total})

generos = {}
lista = list(artistas)
for i in range(0, len(lista), 50):
    for a in sp.artists(lista[i:i + 50])["artists"]:
        if a:
            generos[a["id"]] = ", ".join(a.get("genres", []))

for f in filas:
    f["generos"] = " | ".join(generos.get(x, "") for x in f["artista_ids"].split("|") if x)
    del f["artista_ids"]

with open(os.path.join(CARPETA, "canciones.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()) if filas else ["playlist"])
    w.writeheader()
    w.writerows(filas)

with open(os.path.join(CARPETA, "playlists.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["playlist", "playlist_id", "propia", "canciones"])
    w.writeheader()
    w.writerows(resumen)

print(f"{len(resumen)} playlists, {len(filas)} canciones. Guardado en canciones.csv y playlists.csv")
