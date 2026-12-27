#!/usr/bin/env python3
"""Mix the sound of every film and every talk during play:
  ~/.cache/clap-venv/bin/python tools/film_sound.py [--films m1/seal ...] [--wav]     -> build/sound/<mission id>/{*.ogg,index.json}
Input: missions compiled into build/missions (tools/build_mission.py), voices/lines (tools/voice.py), the game's own effects and score
(DOW4_SFX, DOW4_MUSIC: folders made by dow4-summoning/tools/extract_audio.py). Effects hang on the film's own tracks, so a film that is
re-timed only has to be mixed again. The result holds recordings of the game: for the owner's machines only, never publish it."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "story"), str(ROOT / "tools")]
from casting import spoken  # noqa: E402
from own_sounds import stand_in  # noqa: E402
from score import SCORE  # noqa: E402
from sound_key import sound_key  # noqa: E402

SFX = Path(os.environ.get("DOW4_SFX", ROOT / "../dow4-summoning/assets/sfx"))
MUSIC = Path(os.environ.get("DOW4_MUSIC", ROOT / "../dow4-summoning/assets/music"))
OWN = Path(os.environ.get("OWN_SFX", ROOT / "../glitchbound/assets/audio/gen"))
SR = 48000
ONLY_OWN = "--own" in sys.argv  # nothing of the game in it: the sound that may be passed on
db = lambda d: 10 ** (d / 20)


# ---------------------------------------------------------------- sound as arrays
def filt(x, lo=None, hi=None, o=2):
    if lo:
        x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi:
        x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x


@lru_cache(maxsize=160)
def _load(p, semi):
    x, r = sf.read(p, always_2d=True)
    x = resample_poly(x, max(1, int(round(SR * 1000 * 2 ** (-semi / 12) / r))), 1000, axis=0)
    x = x.repeat(2, 1) if x.shape[1] == 1 else x[:, :2]
    return x / (np.abs(x).max() + 1e-9)


def snd(name, semi=0.0):
    """an effect at 48 kHz stereo, peak 1; semi < 0 plays it slower and deeper"""
    if ONLY_OWN and not name.startswith("own:"):
        made = stand_in(name)
        if not isinstance(made, tuple):
            made = resample_poly(made, max(1, int(round(1000 * 2 ** (-semi / 12)))), 1000, axis=0)
            return made / (np.abs(made).max() + 1e-9)
        name, semi = made[0], semi + made[1]
    p = OWN / f"{name[4:]}.ogg" if name.startswith("own:") else SFX / f"{name}.wav"
    return _load(str(p), round(semi, 2))


def fade(x, a=.004, r=.05):
    x = x.copy()
    a, r = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(r * SR)))
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-r:] *= np.linspace(1, 0, r)[:, None]
    return x


def loop(x, d, skip=0.0, xf=.8):
    n, k = int(d * SR), min(int(xf * SR), len(x) // 3)
    y, w, out, i = x.copy(), np.linspace(0, 1, k)[:, None] ** .5, np.zeros((int((d + skip) * SR) + len(x), 2)), 0
    y[:k] *= w
    y[-k:] *= w[::-1]
    while i < n + int(skip * SR):
        out[i:i + len(y)] += y
        i += len(y) - k
    return out[int(skip * SR) + k:][:n]


def rms(x):
    return float(np.sqrt((x ** 2).mean()) + 1e-9)


def level(x, target):
    """bring the loud half of a sound to `target` dB (rms), so that recordings can be balanced by number"""
    h = SR // 10
    e = np.sqrt((x[:len(x) // h * h].reshape(-1, h * x.shape[1]) ** 2).mean(1)) if len(x) >= h else np.array([rms(x)])
    return x * db(target) / (np.sort(e)[len(e) // 2:].mean() + 1e-9)


def boom(d=3.0, f0=34.0, f1=115.0, k=9.0, dec=1.5):
    t = np.arange(int(d * SR)) / SR
    s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.exp(-t * k)) / SR) * np.exp(-t * dec))
    return np.stack([s, s], 1) / np.abs(s).max()


@lru_cache(maxsize=16)
def bell(f, d=9.0, seed=0):
    """a church bell: the partials of a tuned bell, each slightly doubled so that it beats"""
    rng, t, out = np.random.default_rng(seed), np.arange(int(d * SR)) / SR, 0
    for r, a, dec in ((.5, .55, .28), (1, 1, .42), (1.19, .75, .6), (1.5, .4, .8), (2, .8, .9), (2.51, .32, 1.5), (2.66, .28, 1.6), (3.01, .3, 2.0), (4.17, .22, 3.0), (5.43, .14, 4.4), (6.8, .1, 6)):
        ph = rng.uniform(0, 6.28, 4)
        out = out + a * np.exp(-t * dec)[:, None] * np.stack([np.sin(2 * np.pi * f * r * t + ph[0]) + .6 * np.sin(2 * np.pi * f * r * 1.0016 * t + ph[1]),
                                                              np.sin(2 * np.pi * f * r * t + ph[2]) + .6 * np.sin(2 * np.pi * f * r * 1.0021 * t + ph[3])], 1)
    strike = filt(rng.standard_normal((int(.05 * SR), 2)), 900, 5000) * np.exp(-np.arange(int(.05 * SR)) / SR * 90)[:, None]
    out[:len(strike)] += .5 * strike
    return out / np.abs(out).max()


# ---------------------------------------------------------------- rooms
#        seconds, brightness, first echoes (ms), wet for voices, wet for effects
ROOMS = {"chapel": (3.6, 5200, (23, 41, 67, 97), .30, .5), "ruin": (1.8, 5200, (29, 53, 88), .16, .3), "crypt": (3.0, 3600, (17, 29, 44, 71), .30, .5), "vigil": (1.7, 4200, (11, 19, 27, 43), .20, .35),
         "sleepers": (3.0, 4200, (19, 37, 61, 90), .24, .5), "dig": (2.0, 4600, (38, 71, 104), .13, .35), "basin": (3.4, 3800, (47, 83, 131), .18, .45), "road": (1.3, 4200, (61, 110), .05, .2), "post": (1.2, 4200, (43, 97), .05, .2),
         "fold": (1.0, 3600, (31, 77), .05, .15), "vista": (2.8, 2600, (90, 170), .06, .4), "pad": (1.5, 4600, (27, 66, 120), .09, .3)}


@lru_cache(maxsize=16)
def room(name):
    sec, hi, first, _, _ = ROOMS[name]
    rng, t = np.random.default_rng(len(name) * 7), np.arange(int(sec * 1.2 * SR)) / SR
    ir = np.stack([filt(rng.standard_normal(len(t)), 170, hi, 1) * np.exp(-t * 6.9 / sec) + .8 * filt(rng.standard_normal(len(t)), 110, hi * .3, 1) * np.exp(-t * 5.2 / sec) for _ in (0, 1)], 1)
    ir[:int(first[0] / 1000 * SR)] *= .1
    for i, m in enumerate(first):
        for c in (0, 1):
            ir[int(m / 1000 * SR * (1 + .07 * c)), c] += 7.0 / (i + 1)
    return ir / np.sqrt((ir ** 2).sum(0))


# ---------------------------------------------------------------- what lies under a place: (sound, skip, level dB, semitones)
BEDS = {"chapel": [("atmo_hiveCity_day_base", 12, -41, -3), ("own:amb_wind_shaft", 0, -44, -4)], "crypt": [("own:amb_crypt_bed", 0, -40, -4), ("atmo_desert_night_base", 40, -46, -9)],
        "dig": [("atmo_desert_day_base", 20, -37, 0), ("sfx_bdg_adm_production1_idle", 0, -46, -4)], "sleepers": [("sfx_bdg_adm_powergenerator_idle", 0, -42, -5), ("own:amb_cold_hum", 0, -45, -3)],
        "road": [("atmo_highlands_night_base", 20, -38, -1), ("own:amb_wind_open", 0, -43, -2)], "post": [("atmo_highlands_night_base", 60, -38, -1), ("own:amb_wind_open", 3, -41, -3)], "vigil": [("own:amb_wind_shaft", 2, -45, -5), ("own:amb_fire_small", 0, -45, 0)],
        "fold": [("atmo_highlands_night_animals", 15, -40, 0), ("atmo_highlands_night_base", 50, -44, 0)], "basin": [("atmo_desert_night_base", 60, -38, -3), ("own:amb_wind_shaft", 4, -45, -7)],
        "vista": [("atmo_hiveCity_night_base", 30, -37, -1), ("own:amb_wind_open", 5, -38, 0)], "ruin": [("atmo_hiveCity_night_base", 10, -39, -2), ("own:amb_wind_shaft", 1, -43, -3)], "pad": [("atmo_hiveCity_night_base", 50, -37, 0), ("atmo_combat_light", 20, -44, -2)]}


class Mix:
    def __init__(self, length, home, seed):
        self.L, self.N, self.home = length, int(length * SR), home
        self.pad = 6 * SR
        self.bus = {k: np.zeros((self.N + self.pad, 2)) for k in ("music", "bed", "fx", "voice")}
        self.send = {}
        self.rng = np.random.default_rng(seed)
        self.notes = []

    def put(self, bus, x, at, g=0.0, pan=0.0, wet=None, where=None, peak=False):
        """at = second it starts, or (peak) second of its loudest moment"""
        where = where or self.home
        if peak:
            e = np.abs(x).max(1)
            at -= int(np.argmax(e > .8 * e.max())) / SR
        i = int(round(at * SR))
        if i < 0:
            x, i = x[-i:], 0
        n = min(len(x), self.N + self.pad - i)
        if n <= 0:
            return
        y = x[:n] * db(g) * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 2 ** .5
        self.bus[bus][i:i + n] += y
        wet = ROOMS[where][3 if bus == "voice" else 4] if wet is None else wet
        if wet > 0:
            key = (bus, where)
            if key not in self.send:
                self.send[key] = np.zeros((self.N + self.pad, 2))
            self.send[key][i:i + n] += y * wet

    def rooms(self):
        for (bus, where), s in self.send.items():
            ir = room(where)
            self.bus[bus] += np.stack([fftconvolve(s[:, c], ir[:, c])[:len(s)] for c in (0, 1)], 1)


# ---------------------------------------------------------------- voices
VOX_CLICK = None


def speak(who, mood, text):
    """the recorded line as it sounds in its world, without a room; None if it has not been recorded"""
    from voice_files import line_file
    f = line_file(who, mood, text)
    if not f.exists():
        return None
    x, r = sf.read(f)
    x = resample_poly(x, SR // 1000, r // 1000) if r != SR else x
    h = SR // 100
    e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1))
    on = np.nonzero(e > e.max() * .03)[0]
    x = x[max(0, on[0] * h - h * 3):min(len(x), (on[-1] + 14) * h)]
    x = x[:, None].repeat(2, 1)
    x = level(filt(x, 75), -17)
    if who in ("vael", "ossian") and mood != "dying":  # big men in armour: a little chest, a little grille
        x = x + .35 * filt(np.tanh(x * 3), 70, 170) + .12 * filt(np.tanh(x * 4), 1500, 4200)
    elif who == "tal":
        x = .8 * x + .35 * filt(np.tanh(x * 5), 500, 3600)
    elif who == "magos":
        t = np.arange(len(x)) / SR
        low = stretch(x, semi=-4)[:len(x)]
        x = .7 * x + .5 * np.pad(low, ((0, len(x) - len(low)), (0, 0))) + .3 * filt(x * np.sin(2 * np.pi * 47 * t)[:, None], 120, 3800)
    elif who == "vox" or who == "idris":  # over the radio
        x = filt(filt(x, 380, 3100, 3), None, None)
        x = np.tanh(x * 4) * .55 + .006 * np.random.default_rng(3).standard_normal(x.shape)
        k = filt(np.random.default_rng(5).standard_normal((int(.045 * SR), 2)), 900, 3000) * .5
        x = np.concatenate([fade(k, .002, .02), fade(x, .02, .02), fade(k * .7, .002, .03)])
    elif who == "bells":
        lo, hi = stretch(x, semi=-7), stretch(x, semi=5)
        n = max(len(x), len(lo), len(hi)) + SR // 3
        p = lambda y, d=0: np.pad(y, ((d, n - len(y) - d), (0, 0)))
        x = .6 * p(x) + .55 * p(lo, SR // 40) * [1.2, .7] + .3 * p(hi, SR // 25) * [.6, 1.3]
        rev = fftconvolve(x[::-1].mean(1), room("crypt")[:, 0])[:n + SR]
        x = np.pad(x, ((SR, 0), (0, 0))) + .35 * level(np.stack([rev[::-1], np.roll(rev[::-1], 300)], 1), -22)[:n + SR]
    return level(fade(x, .003, .06), -20 if who == "bells" else -17)


def stretch(x, tempo=1.0, semi=0.0):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"rubberband=tempo={tempo:.4f}:pitch={2 ** (semi / 12):.5f}:pitchq=quality", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, "<f4").reshape(-1, 2).astype(float)


def voices(m, lines, scene, where, hits=()):
    """every line at its second; a line that is too long for its place is spoken a little faster"""
    t, starts = 0, []
    for sp, text, n in lines:
        starts.append((t, sp, text, n))
        t += n
    for i, (at, sp, text, n) in enumerate(starts):
        if not sp:
            continue
        who, mood, say = spoken(sp, text, scene)
        x = speak(who, mood, say) if who and say else None
        if x is None:
            m.notes.append(f"no recording: {who}/{mood}: {(say or '')[:40]}")
            continue
        end = next((s[0] for s in starts[i + 1:] if s[1]), m.L)
        lead = 1.0 if who == "bells" else 0.0
        space = min(n + 1.2, end - at) - .3
        d = len(x) / SR - lead
        if d > space:
            k = min(1.2, d / space)
            x = stretch(x, tempo=k)
            m.notes.append(f"line at {at}: {d:.1f} s in {space:.1f} s, sped up {k:.2f}" + ("" if d / k <= space + .25 else "  STILL TOO LONG"))
        if who == "bells":  # a whisper is lost in a blow: it comes when the blow has passed
            blow = max((h[0] for h in hits if -.5 < h[0] - at < 1.5), default=None)
            at = at if blow is None else min(blow + 1.5, at + max(0, n - d))
        pan = {"vael": -.08, "ossian": .1, "marek": .12, "tal": .1}.get(who, 0)
        m.put("voice", x, at + .15 - lead, -2 if who == "bells" else 0, pan, wet={"bells": .8, "vox": .03}.get(who), where=where(at))


# ---------------------------------------------------------------- effects from the film's own tracks
def keys(tr):
    return tr["lin"] if isinstance(tr, dict) else tr


def value(k, t):
    return float(np.interp(t, [q[0] for q in k], [q[1] for q in k]))


def turns(k):
    """[(second, from, to, seconds it takes)] for each change of a track"""
    return [(a[0], a[1], b[1], b[0] - a[0]) for a, b in zip(k, k[1:]) if a[1] != b[1]]


def effects(m, f, where):
    tr, rng = {k: keys(v) for k, v in f["tracks"].items()}, m.rng
    ex = "sfx_Impact_Explosion_"

    def shut(name, at):
        return any(k.startswith(name) for k in tr)

    strikes, lamps, dark = [], [], []
    for name, k in tr.items():
        s, _, rest = name.partition(".")
        item, _, val = rest.rpartition(".")
        ch = turns(k)
        if val == "swing":  # the clapper meets the bell at the end of each swing
            f0 = {"bell": 92, "bell2": 147, "bell3": 196}.get(item, 120)
            half, i = np.pi / 2.1, 0
            while (i + .5) * half < f["length"]:
                t = (i + .5) * half + .06
                a = value(k, t)
                if a > 7.5:
                    m.put("fx", bell(f0, seed=f0), t, -21 + 4 * min(1, a / 25) - (0 if item == "bell" else 4) - 6 * min(1, max(0, t - k[0][0] - 9) / 8), (0, -.35, .4)[len(item) % 5 % 3 if item != "bell" else 0], where=s)
                elif a > .8 and item == "bell":  # only rope and headstock
                    m.put("fx", fade(filt(snd("own:chain_clink_%d" % (i % 3 + 1), -12), 90, 2400)), t, -27 + a, .1, where=s)
                i += 1
        elif val == "age":
            for at, a, b, d in ch:
                if a == -1 and d < .1:
                    strikes.append((at + d, s, tr.get(f"{s}.{item}_l.power")))
        elif val == "y" and item == "lander":
            t0, t1, t2 = ch[0][0], ch[0][0] + 2, ch[-1][0] + ch[-1][3]
            idle = level(loop(snd("sfx_engine_repulsorexec_single_loop_01", -5), t0 + 1.5), -33)
            m.put("bed", fade(idle, 1, 1.5), 0, 0, where=s)
            up = loop(snd("sfx_engine_repulsorexec_single_loop_01", -2), t2 - t0 + 3)
            tt = np.arange(len(up)) / SR
            up = level(up + .8 * loop(snd("sfx_walk_voiddragonmax_one_move_loop_01", 2), t2 - t0 + 3)[:len(up)], -20)
            m.put("fx", fade(up * np.interp(tt, (0, 1.5, t1 - t0 + 2, (t2 - t0) * .75, t2 - t0 + 3), (0, .7, 1, .3, 0))[:, None], .5, 1), t0 - 1.2, 0, where=s)
            m.put("fx", snd("sfx_dply_spm_thunderhawk_pickup_01"), t0 - .4, -10, .1, where=s)
            m.put("fx", filt(snd("sfx_bdg_spm_production1_s1_prod_transit_end", -3), 60), max(0, t0 - 3.4), -14, .1, where=s)  # the ramp
        elif item == "thirster" and val == "y":
            rise = next((c for c in ch if c[2] > c[1]), None)
            if rise:
                at, d = rise[0], rise[3]
                for i in range(int(d / 1.25) + 1):  # it climbs out: weight on stone, nearer each time
                    t = at + .5 + i * 1.25
                    m.put("fx", fade(snd("sfx_Impact_Melee_StompVehicle_on_Stone_%02d" % ((10, 6, 9, 1, 5)[i % 5]), -4)[:int(.9 * SR)], .001, .6), t, -15 + 9 * i * 1.25 / d, .1 * (-1) ** i, where=s)
                    m.put("fx", boom(.7, 44, 130, 24, 7), t, -17 + 9 * i * 1.25 / d, where=s)
        elif val == "power" and item.startswith("mast"):
            lamps += [(at + d * .5, b > a, s) for at, a, b, d in ch if a == 0 or b == 0]
        elif val == "glass" and k[0][1] >= 5 and k[-1][1] == 0:
            dark += [(at, s) for at, a, b, d in ch if b == 0]
        elif val == "power" and item.startswith("rl") and k[-1][1] == 0:
            dark += [(at, s) for at, a, b, d in ch if b == 0]
        elif val == "power" and item.startswith("eye") and len(item) > 3:  # an engine wakes
            for at, a, b, d in ch:
                if a == 0 and b > 0:
                    m.put("fx", snd("sfx_bdg_adm_production1_prod_fin", -5), at, -17, .5 * (-1) ** int(item[3:]), where=s)
                    m.put("fx", fade(level(loop(snd("sfx_engine_kastelan_single_loop_01", -3), f["length"] - at + 1), -39), .8, 1.5), at, 0, .5 * (-1) ** int(item[3:]), where=s)
        elif val == "glass" and item.startswith("ob"):  # letters light up in a stone
            for at, a, b, d in ch:
                if a == 0 and b > 0:
                    m.put("fx", filt(snd("sfx_destruction_generic_stone_large_%02d" % (len(name) % 5 + 1), -7), 60, 5000), at, -21, rng.uniform(-.6, .6), where=s)
                    m.put("fx", filt(snd("sfx_abi_nec_chronomancuniq_invulnerabilitySave_%02d" % (sum(map(ord, item)) % 10 + 1), -8), 90, 6000), at, -23, rng.uniform(-.6, .6), where=s)
        elif val == "power" and item in ("tear", "rift"):
            for at, a, b, d in ch:
                if a == 0 and b > 0:  # something stands open from here on
                    por = np.tanh(loop(snd("sfx_walk_voiddragonmax_one_move_loop_01", -2), f["length"] - at + 1) * 1.8)
                    if s == m.home:
                        m.put("fx", fade(level(filt(por, 45, 3200), -31), .3, 2), at, 0, wet=.15, where=s)
        elif val == "power" and item == "bolts":
            for at, a, b, d in ch:
                if a == 0 and b > 0:
                    t = at
                    while t < f["length"] - 2:
                        m.put("fx", filt(snd("sfx_Impact_Ranged_ElecLarge_on_Stone_%02d" % rng.integers(1, 11), rng.uniform(-5, 0)), 130), t, -26 + rng.uniform(-3, 3) + 6 * np.exp(-(t - at) / 3), rng.uniform(-.8, .8), .7, where=s)
                        t += rng.exponential(1.1) + .15
        elif val == "power" and item.startswith("blaze") and not item.endswith("_l"):
            for at, a, b, d in ch:
                if a == 0:
                    m.put("fx", fade(level(filt(loop(snd("amb_Destruction_Fire_01", -6), f["length"] - at + 1, rng.uniform(0, 5)), 40, 1500), -40), d, 2), at, 0, rng.uniform(-.5, .5), where=s)
        elif val == "scale" and item.startswith("turned"):
            for at, a, b, d in ch:
                m.put("fx", snd("sfx_abi_nec_chronomancuniq_timefreeze_single_start_single_stop_01", -6), at + d, -17, .3, where=s, peak=True)
        elif rest == "people.z" or rest == "pilgrims.z":
            w = np.zeros((int(m.L * SR), 2))
            for i in range(5):
                w += np.roll(loop(snd("sfx_walk_guardsman_many_move_loop_%02d" % (i % 3 + 1), -2.5 - i * .7), m.L, i * .37)[:len(w)], 411 * i, 1 if i % 2 else 0)
            m.put("bed", fade(level(filt(w, 120, 2600), -39 if rest[0] == "p" and s == "road" else -43), 2, 2), 0, 0, wet=.3, where=s)
    # candles and road lamps going out, thinned so that a pair is one sound
    last = -9
    for at, s in sorted(dark):
        if at - last > .2:
            m.put("fx", fade(filt(snd("own:amb_fire_small")[int(.4 * SR):int(.75 * SR)], 300, 5200), .005, .3), at, -18, rng.uniform(-.4, .4), where=s)
            m.put("fx", fade(filt(rng.standard_normal((int(.35 * SR), 2)), 250, 1800) * .2, .05, .28), at, -14, rng.uniform(-.4, .4), where=s)
            last = at
    for at, on, s in sorted(lamps):
        m.put("fx", snd("sfx_step_knightcastellan_single_%02d" % (int(at * 3) % 9 + 1), 3), at, -26 if on else -16, rng.uniform(-.6, .6), where=s, peak=True)
        if on:
            m.put("fx", fade(level(loop(snd("sfx_engine_servoskull_single_loop_01", -12), 5), -40), .05, 3), at, 0, where=s)
    # the fleet's lances: light first, the blow with the shake of the camera
    hits = {round(h[0], 2): h for h in f.get("hits", [])}
    used = set()
    def dies(x, sec):  # a blow that makes room for the next
        return x * np.exp(-np.maximum(0, np.arange(len(x)) / SR - .5) / sec)[:, None]

    strikes.sort(key=lambda q: q[0])
    for i, (at, s, lamp) in enumerate(strikes):
        big = max((q[1] for q in lamp), default=6e5) / 2.4e6 if lamp else .3
        far, gap = s, strikes[i + 1][0] - at if i + 1 < len(strikes) else 9
        tail = min(3.0, gap * .45)
        m.put("fx", filt(snd("sfx_strat_spm_attack_orbitalbeam_start_01", rng.uniform(-3, 0)), 50), at - .05, -19 + 11 * big, rng.uniform(-.4, .4), where=far)
        h = min((q for q in hits.values() if 0 <= q[0] - at < .6), key=lambda q: q[0], default=None)
        t = h[0] if h else at + .1
        used.add(t)
        m.put("fx", dies(filt(snd("sfx_strat_spm_attack_orbitalbeam_impact_%02d" % (i % 5 + 1), -3), 30, 6500), tail + 2.8), t, -15 + 13 * big, rng.uniform(-.3, .3), where=far, peak=True)
        m.put("fx", dies(snd(ex + "Doomsdayblaster_%02d" % (i % 5 + 1), -4), tail), t + .05, -15 + 13 * big, rng.uniform(-.3, .3), where=far)
        m.put("fx", dies(boom(3.5, 28, 95, 7, 1.2), tail), t, -14 + 11 * big, where=far)
    clips = {round(c[0], 1): c for c in f.get("clips") or []}
    for at, power, *_ in f.get("hits", []):
        if at in used:
            continue
        beast = any(c[1].endswith("thirster") and 0 <= at - c[0] < 1 for c in clips.values())
        g = -15 + 7 * min(power, 1.6)
        m.put("fx", snd(ex + "Artillery_%02d" % (int(at) % 10 + 1), -3), at, g, where=where(at), peak=True)
        m.put("fx", boom(1.2 + 1.6 * power, 34, 115, 10, 2.6 - power), at, g - 3, where=where(at))
        if power >= .5:
            m.put("fx", filt(snd("sfx_destruction_modules_brick_large_%02d" % (int(at) % 3 + 1), -2), 50), at + .1, g - 8, .1, where=where(at))
        if power > 1.1:
            m.put("fx", snd("sfx_abi_nec_voiddragon_spear_impact_01", -3), at, g - 1, where=where(at), peak=True)
            w = snd(ex + "Doomsdayblaster_02")[::-1]
            m.put("fx", fade(w[-int(2.6 * SR):], 2.2, .004), at - 2.62, g - 8, wet=.1, where=where(at))
        if beast:
            packs = ROOT / "../dow4-daemons/out/audio/speech"
            for name, semi, v, p in (("khorne_herald/ability/blood_frenzy", -5, 0, 0), ("juggernaut/unit_complete/unit_complete1", -4, -3, -.35), ("soul_grinder/selection/selection2", -3, -4, .35)):
                p_ = OWN / f"zombie_groan_{1 - semi - 3}.ogg" if ONLY_OWN else packs / f"{name}.ogg"
                semi -= 9 if ONLY_OWN else 0
                if p_.exists():
                    m.put("fx", fade(np.tanh(_load(str(p_), semi) * 1.7)[:int(2.6 * SR)], .02, 1), at - .5, g - 3 + v, p, where=where(at))
    for at, item, clip, *_ in f.get("clips") or []:
        if clip == "melee_1" and item.endswith("changed"):
            for i in range(4):
                m.put("fx", filt(snd("own:zombie_groan_%d" % (i + 1), -7), 60, 3800), at + i * 1.7, -22, (-1) ** i * .5, where=item.split(".")[0])


# ---------------------------------------------------------------- score
def score(m, cues, f):
    for c in cues:
        c = c(f) if callable(c) else c
        at, piece, skip, length, lev, a, r = c
        p = MUSIC / f"{piece}.wav"
        info = sf.info(p)
        if at < 0:
            skip, length, at = skip - at, length + at, 0
        length = min(length, info.duration - skip, m.L + 2 - at)
        x, _ = sf.read(p, start=int(skip * info.samplerate), frames=int(length * info.samplerate), always_2d=True)
        x = x if info.samplerate == SR else resample_poly(x, SR, info.samplerate)
        g = db(lev) / (rms(x) + 1e-9)
        m.put("music", fade(x * g, a, r), at, 0, wet=0)


# ---------------------------------------------------------------- balance
def env(x, a, r):
    h = 48
    e = np.abs(x).max(1)
    e = e[:len(e) // h * h].reshape(-1, h).max(1)
    y, ka, kr, v = np.zeros_like(e), np.exp(-h / SR / a), np.exp(-h / SR / r), 0.0
    for i, q in enumerate(e):
        k = ka if q > v else kr
        v = k * v + (1 - k) * q
        y[i] = v
    return np.interp(np.arange(len(x)), np.arange(len(y)) * h, y)[:, None]


def limit(x, ceil):
    g = np.minimum(1, ceil / (np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1) + 1e-9))
    w = int(.004 * SR)
    q = np.lib.stride_tricks.sliding_window_view(np.pad(g, (w, w), "edge"), 2 * w + 1).min(1)
    k = np.hanning(2 * w + 1)
    return x * np.convolve(np.pad(q, (w, w), "edge"), k / k.sum(), "valid")[:, None]


def finish(m, black=None):
    m.rooms()
    b = m.bus
    ev, ef = env(b["voice"], .015, .45), env(b["fx"], .005, .3)
    duck = lambda e, th, depth: db(-depth * np.clip((20 * np.log10(e + 1e-6) - th) / 12, 0, 1))
    b["music"] *= duck(ev, -30, 7) * duck(ef, -12, 6)
    b["bed"] *= duck(ev, -30, 4)
    b["fx"] *= duck(ev, -26, 6)
    x = filt(sum(b.values()), 26)
    low = sosfiltfilt(butter(2, 110, "low", fs=SR, output="sos"), x, axis=0)
    x = x - low + .7 * low + .14 * filt(np.tanh(low * 3), 90, 420)  # overtones for small speakers
    e = env(x, .01, .2)
    x *= db(-.35 * np.clip(20 * np.log10(e + 1e-6) + 7, 0, 30))
    x = x[:m.N]
    if black:  # the sound leaves with the picture, a moment later
        k = keys(black)
        if k[-1][1] >= 1 and len(k) > 2:
            t = np.arange(len(x)) / SR
            a, z = k[-2][0], m.L
            x *= np.interp(t, (a, max(a + .5, z - .05)), (1, 0))[:, None] ** .8
        else:  # it ends in the light: the last blow rings out over the end
            x[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))[:, None] ** 1.5
    return limit(x * db(2), db(-1.2))


def loudness(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode()
    tail = p[p.rfind("Summary"):]
    return {k: float(tail.split(k + ":")[1].split()[0]) for k in ("I", "LRA", "Peak")}


def write(x, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "6", str(path)], input=x.astype("<f4").tobytes(), check=True)


def mix_film(spec, short, d, stems=None):
    f = d["film"]
    home = f["sets"][0]
    cuts = [(s["t"], s.get("in", home)) for s in f["shots"]]
    where = lambda t: next((w for a, w in reversed(cuts) if a <= t + .01), home)
    fades = keys(f["tracks"].get("black", [[0, 0], [1, 1]]))[-1][1] >= 1
    m = Mix(f["length"] + (0 if fades else 4), home, int(hashlib.sha1(short.encode()).hexdigest()[:8], 16))
    # beds follow the place on the screen
    spans = []
    for a, w in cuts:
        if not spans or spans[-1][1] != w:
            spans.append([a, w])
    for i, (a, w) in enumerate(spans):
        z = spans[i + 1][0] if i + 1 < len(spans) else m.L + 1
        for name, skip, lev, semi in BEDS.get(w, []):
            m.put("bed", fade(level(loop(snd(name, semi), z - a + 1, skip), lev), 1.2 if i == 0 else .25, .8), a, 0, wet=0, where=w)
    effects(m, f, where)
    if not ONLY_OWN:
        score(m, SCORE.get(short, []), f)
    voices(m, d["lines"], short, where, f.get("hits", []))
    if stems:
        for k, v in m.bus.items():
            sf.write(stems / f"{short}_{k}.wav", np.clip(v[:m.N], -1, 1), SR)
    x = finish(m, f["tracks"].get("black"))
    return x, m.notes


def mix_talk(spec, short, d):
    m = Mix(sum(n for _, _, n in d["lines"]) + 1, "road", 1)
    voices(m, d["lines"], short, lambda t: "road")
    m.bus["voice"] *= db(1)
    m.rooms()
    return limit(m.bus["voice"][:m.N], db(-1.5)), m.notes


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--films", nargs="*", help="only these: m1/seal")
    ap.add_argument("--own", action="store_true", help="only our own voices and effects, into build/sound-own; the game's music plays on under it")
    ap.add_argument("--wav", action="store_true", help="also stems and the mix as wav, in build/sound/wav")
    a = ap.parse_args()
    for sp in sorted((ROOT / "missions").glob("ld_m?.json")):
        spec = json.loads(sp.read_text())
        built = next((p for p in (ROOT / "build/missions").glob("*/film.json") if p.parent.name == spec["id"]), None)
        if not built:
            sys.exit(f"compile {sp.name} first: tools/build_mission.py {sp} --out build/missions")
        home = ROOT / ("build/sound-own" if a.own else "build/sound")
        out = home / spec["id"]
        out.mkdir(parents=True, exist_ok=True)
        wav = home / "wav"
        wav.mkdir(exist_ok=True)
        old = json.loads((out / "index.json").read_text()) if (out / "index.json").exists() else {}
        index = {**({"keepMusic": True} if a.own else {}), "films": {}, "talks": {}, "made": old.get("made", {})}
        for short, d in spec["dialogs"].items():
            film = "film" in d
            pre = "ig_" if film or d.get("cutscene") else "bs_"
            if film:
                if pre + short not in json.loads(built.read_text())["films"]:
                    sys.exit(f"{built} has no film {pre + short}")
                index["films"][pre + short] = f"{short}.ogg"
            else:
                if pre + short not in json.loads(built.read_text())["talks"]:
                    sys.exit(f"{built} has no talk {pre + short}")
                index["talks"][pre + short] = f"{short}.ogg"
            tag = f"{sp.stem[3:]}/{short}"
            if a.films and tag not in a.films:
                continue
            x, notes = mix_film(spec, short, d, wav if a.wav else None) if film else mix_talk(spec, short, d)
            write(x, out / f"{short}.ogg")
            if film:
                index["made"][pre + short] = sound_key(json.loads(built.read_text())["films"][pre + short])
            if a.wav:
                sf.write(wav / f"{short}.wav", x, SR)
            q = loudness(x)
            print(f"{tag:15s} {len(x) / SR:6.1f} s  {q['I']:6.1f} LUFS  range {q['LRA']:4.1f}  peak {q['Peak']:5.1f}" + "".join("\n      " + n for n in notes), flush=True)
        (out / "index.json").write_text(json.dumps(index, indent=1))
