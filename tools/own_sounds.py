"""Our own stand-ins for the game's effects, for the sound that may be passed on (tools/film_sound.py --own).

Every name of a game recording that film_sound.py uses maps to a sound made by numbers: one of glitchbound's (tools/gen_sfx.py there,
procedural too) or one made here. A name without a stand-in is an error, so nothing of the game slips in."""
import re
import zlib

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def _f(x, lo=None, hi=None, o=2):
    if lo:
        x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi:
        x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x


def _noise(rng, d):
    return rng.standard_normal((int(d * SR), 2))


def engine(rng, f, d=8.0, rough=.5, hiss=1800):
    """a big motor: a hum with uneven beats, and the air it moves; its ends meet, so it loops"""
    t = np.arange(int(d * SR)) / SR
    f = round(f * d) / d  # whole waves
    hum = sum(np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) / k ** 1.1 for k in (1, 2, 3, 4, 6, 9))
    beat = 1 + rough * .5 * np.sin(2 * np.pi * round(f / 6 * d) / d * t)
    air = _f(_noise(rng, d), 60, hiss)
    return np.tanh((hum * beat)[:, None] * .5 + air * rough * 1.5)


def crumble(rng, d=2.6, heavy=1.0):
    """stone that breaks: one crack, then pieces that fall further and further apart"""
    x = np.zeros((int(d * SR), 2))
    for i, at in enumerate([0.0, *np.cumsum(rng.exponential(.045, 60) * np.linspace(.4, 2.2, 60))]):
        n = int(rng.uniform(.03, .16) * SR)
        a = int(at * SR)
        if a + n >= len(x):
            break
        p = _f(rng.standard_normal((n, 2)), 70, rng.uniform(500, 3800 / heavy)) * np.exp(-np.arange(n) / n * 6)[:, None]
        x[a:a + n] += p * (2.4 if i == 0 else rng.uniform(.2, 1) * np.exp(-at * 1.3)) * [rng.uniform(.5, 1), rng.uniform(.5, 1)]
    return x + .5 * _f(_noise(rng, d), 40, 300) * np.exp(-np.arange(len(x)) / SR * 2.2)[:, None]


def march(rng, d=8.0):
    """many feet, no step together"""
    x = np.zeros((int(d * SR), 2))
    for who in range(14):
        gap, at, pan = rng.uniform(.52, .64), rng.uniform(0, .6), rng.uniform(.3, 1, 2)
        while at < d - .2:
            n = int(.11 * SR)
            a = int(at * SR)
            x[a:a + n] += _f(rng.standard_normal((n, 2)), 90, rng.uniform(500, 1500)) * np.exp(-np.arange(n) / n * 7)[:, None] * pan * rng.uniform(.4, 1)
            at += gap * rng.uniform(.93, 1.07)
    return x


def battle(rng, d=40.0):
    """a fight behind the horizon: guns that roll, single shells"""
    x = np.zeros((int(d * SR), 2))
    for _ in range(26):
        at, n = rng.uniform(0, d - 3), int(rng.uniform(.6, 2.2) * SR)
        a = int(at * SR)
        x[a:a + n] += _f(rng.standard_normal((n, 2)), 28, rng.uniform(90, 260)) * np.exp(-np.arange(n) / n * 5)[:, None] * rng.uniform(1, 5) * rng.uniform(.4, 1, 2)
    for _ in range(18):
        at, gap = rng.uniform(0, d - 3), rng.uniform(.07, .13)
        pan, far = rng.uniform(.3, 1, 2), rng.uniform(300, 900)
        for i in range(rng.integers(4, 14)):
            a, n = int((at + i * gap) * SR), int(.05 * SR)
            x[a:a + n] += _f(rng.standard_normal((n, 2)), 150, far) * np.exp(-np.arange(n) / n * 6)[:, None] * pan * .7
    return x


def lance(rng, d=2.2):
    """a beam that comes down: a tone that falls out of the sky, tearing air"""
    t = np.arange(int(d * SR)) / SR
    tone = np.sin(2 * np.pi * np.cumsum(90 + 1500 * np.exp(-t * 3.2)) / SR) * np.exp(-t * 1.5)
    return np.tanh(tone[:, None] * 1.4 + _f(_noise(rng, d), 300, 6500) * (np.exp(-t * 2.4) * .8)[:, None])


OWN = "own:"
TABLE = [  # pattern of the game's name -> one of glitchbound's (with semitones), or a sound made here
    (r"atmo_combat", battle, 0), (r"atmo_hiveCity", OWN + "amb_street_bed", -5), (r"atmo_desert_night", OWN + "amb_wind_shaft", -4), (r"atmo_desert_day", OWN + "amb_wind_open", 0),
    (r"atmo_highlands_night_animals", OWN + "amb_crypt_bed", 2), (r"atmo_highlands", OWN + "amb_wind_open", -3), (r"sfx_bdg_adm_\w+_idle", OWN + "amb_cold_hum", -7),
    (r"amb_Destruction_Fire", OWN + "amb_fire_hearth", -2), (r"Explosion_(Artillery|Doomsday)", OWN + "new_game_boom", -2), (r"orbitalbeam_impact", OWN + "new_game_boom", -4),
    (r"orbitalbeam_start", lance, 0), (r"voiddragon_spear", OWN + "spell_force", -5), (r"invulnerabilitySave", OWN + "ward", -6), (r"timefreeze", OWN + "spell_necrotic", -3),
    (r"ElecLarge", OWN + "spell_lightning", -2), (r"StompVehicle", OWN + "claw_slam_1", -7), (r"step_knight", OWN + "claw_slam_2", -5), (r"prod_transit_end", OWN + "claw_slam_3", -9),
    (r"production1_prod_fin", OWN + "shard_in", -14), (r"thunderhawk_pickup", OWN + "transition_whoosh", -12),
    (r"destruction_(generic|modules)", crumble, 0), (r"walk_guardsman", march, 0), (r"engine_repulsor", lambda r: engine(r, 41, rough=.8), 0),
    (r"engine_kastelan", lambda r: engine(r, 52, rough=.4, hiss=900), 0), (r"engine_servoskull", lambda r: engine(r, 100, rough=.15, hiss=3000), 0), (r"voiddragonmax", lambda r: engine(r, 33, rough=1.0, hiss=700), 0)]


def stand_in(name):
    """("own:x", semitones) or a finished sound for a game recording"""
    for pattern, made, semi in TABLE:
        if re.search(pattern, name):
            return (made, semi) if isinstance(made, str) else made(np.random.default_rng(zlib.crc32(name.encode())))
    raise KeyError(f"no stand-in for the game's '{name}': add one to tools/own_sounds.py")
