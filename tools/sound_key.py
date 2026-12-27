"""What a film's sound depends on, as one short word: built into build/sound/*/index.json by film_sound.py, compared by film_assets.py."""
import hashlib
import json


def sound_key(film):
    """film = an entry of "films" in film.json; light, colour and camera moves inside a shot do not matter"""
    shots = [[s["t"], s.get("in")] for s in film["shots"]]
    tracks = {k: v for k, v in film["tracks"].items() if k.split(".")[0] not in ("look", "sun") and not k.endswith(".color")}
    return hashlib.sha1(json.dumps([film["length"], shots, film.get("hits"), film.get("clips"), tracks], sort_keys=True).encode()).hexdigest()[:12]
