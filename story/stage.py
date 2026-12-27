"""Words for writing films and missions in Python; story/last_dawn.py uses them and writes missions/ld_*.json.

Places in a set are [right, up, forward] metres from its origin; power of lamps is in candela, look.ev is the camera's exposure (EV100:
9 daylight at dusk, 6-7 an interior, 5 night), look.fog the distance light travels in the haze.
"""
import math
import re

FIRE = [1.0, .42, .12]
GOLD = [1.0, .72, .38]
PALE = [.78, .86, 1.0]
ICE = [.45, .62, 1.0]
HELL = [1.0, .235, .055]
BLOOD = [1.0, .075, .03]
WARP = [.55, .16, 1.0]
RED = [.42, .05, .045, .8]  # the company's armour, laid over silver figures


class Film:
    """One cutscene. say() returns the second a line starts, so shots can hang on the words."""

    def __init__(self, *sets, preset=None, stay=False):
        self.f = {"sets": list(sets), "shots": [], "tracks": {}, "clips": [], "presets": [], "hits": []}
        self.lines, self.t, self.stay, self.calls = [], 0, stay, []
        if preset:
            self.f["presets"].append([0, preset])

    def pause(self, seconds):
        if seconds:
            self.lines.append([None, "", int(seconds)])
            self.t += int(seconds)
        return self.t

    def say(self, who, text, seconds=None, gap=0):
        """Long enough to read aloud slowly: 2.5 words a second and a breath."""
        self.pause(gap)
        start = self.t
        n = seconds or max(3, math.ceil(len(re.findall(r"\S+", text)) / 2.5 + 1.2))
        self.lines.append([who, text, n])
        self.t += n
        return start

    def shot(self, t, p, l, fov=40, **more):
        self.f["shots"].append({"t": t, "p": p, "l": l, "fov": fov, **more})

    def face(self, t, who, dist=(2.6, 2.1), side=.5, up=1.6, fov=30, look=1.7, **more):
        """Close on somebody's face; who = (place, yaw). dist and side may be pairs: from, to. Ossian swings his hammer on the side > 0: film him from side < 0."""
        (x, y, z), yaw = who
        a = math.radians(yaw)
        two = lambda v: v if isinstance(v, (list, tuple)) else (v, v)
        put = lambda s, u, d: [round(x + math.cos(a) * s + math.sin(a) * d, 3), round(y + u, 3), round(z - math.sin(a) * s + math.cos(a) * d, 3)]
        self.shot(t, [put(two(side)[i], two(up)[i], two(dist)[i]) for i in (0, 1)], put(0, look, 0), fov, **{"focus": -1, "shake": .03, **more})

    def over(self, t, a, b, back=1.5, side=.75, up=2.0, fov=34, push=.35, **more):
        """Over a's shoulder at b."""
        (ax, ay, az), (bx, by, bz) = a[0], b[0]
        d = math.hypot(bx - ax, bz - az)
        fx_, fz_ = (bx - ax) / d, (bz - az) / d
        back, side = back * 1.35, side * 1.45  # power armour is wide
        put = lambda k: [round(ax - fx_ * k + fz_ * side, 3), round(ay + up, 3), round(az - fz_ * k - fx_ * side, 3)]
        self.shot(t, [put(back), put(back - push)], [bx, by + 1.65, bz], fov, **{"focus": -1, "shake": .03, **more})

    def key(self, name, *keys, lin=False):
        keys = [[k[0], *(k[1] if isinstance(k[1], (list, tuple)) else k[1:])] for k in keys]
        self.f["tracks"][name] = {"lin": keys} if lin else keys

    def hold(self, **values):
        """constant values: hold(look_ev=6)"""
        for k, v in values.items():
            self.f["tracks"][k.replace("_", ".", 1)] = [[0, *(v if isinstance(v, (list, tuple)) else [v])]]

    def clip(self, t, who, name, speed=1, loop=True):
        self.f["clips"].append([t, who, name, speed, int(loop)])

    def hit(self, t, power=1, decay=.6):
        self.f["hits"].append([t, power, decay])

    def light(self, t, name):
        self.f["presets"].append([t, name])

    def fades(self, fade_in=2, fade_out=2, end=None):
        self.end = end or self.t + 3
        self.key("black", (0, 1), (fade_in, 0), (self.end - fade_out, 0), (self.end - .2, 1))
        return self

    def done(self):
        f = {k: v for k, v in self.f.items() if v}
        f["shots"].sort(key=lambda s: s["t"])
        f["length"] = self.end
        return {"film": f, "lines": self.lines, "stay": self.stay, "calls": self.calls}


def facing(a, b):
    """yaw of somebody at a who looks at b"""
    return round(math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])), 1)


def ring_at(r, deg, y=0.0):
    a = math.radians(deg)
    return [round(math.sin(a) * r, 3), y, round(math.cos(a) * r, 3)]


def lamp(id, at, power=0, color=FIRE, range=40, **more):
    return {"id": id, "light": "point", "at": at, "power": power, "color": color, "range": range, **more}


def spot(id, at, aim, power=0, color=GOLD, angle=30, range=140, **more):
    return {"id": id, "light": "spot", "at": at, "aim": aim, "power": power, "color": color, "angle": angle, "range": range, **more}


def shape(kind, at=(0, 0, 0), yaw=0, **more):
    if kind == "candles":
        more = {"glass": 9, "color": [1, .55, .18], **more}
    return {"shape": kind, "at": list(at), "yaw": yaw, **more}


def figure(id, model, at, yaw=0, clip=None, **more):
    return {"id": id, "model": model, "at": list(at), "yaw": yaw, **({"clip": clip} if clip else {}), **more}


def fog(id, at, size, mfp=30, color=(1, .93, .86), **more):
    return {"id": id, "fog": size, "at": at, "mfp": mfp, "color": list(color), "power": 1, **more}


def fx(id, kind, at, **more):
    return {"id": id, "fx": kind, "at": list(at), **more}


def fire(id, at, w=2.0, h=3.0, power=1, lamp_power=2500, **more):
    """a flame and the light it gives; both answer to a track through both(): the lamp is <id>_l"""
    return [fx(id, "fire", at, size=[w, h, w], power=power, **more),
            lamp(id + "_l", [at[0], at[1] + h * .6, at[2]], lamp_power * power, FIRE, range=26, flicker=1, shadow=512)]


# ---------------------------------------------------------------- the cathedral of Saint Orison
BAYS, BAY, WIDE, HIGH = 7, 7, 18, 20
FAR = BAYS * BAY  # the altar's end


def cathedral(ruin=.35, burnt=False):
    """Door at the origin, altar and rose window 49 m further in, the broken side on the right."""
    items = [
        shape("nave", id="nave", bays=BAYS, bay=BAY, width=WIDE, height=HIGH, ruin=ruin, glass=0),
        shape("pews", (0, 0, 9), id="pews", rows=9, width=4.6, gap=2.7),
        shape("tower", (-14.5, 0, 1), id="tower", size=8, height=42, ruin=.5 if burnt else 0),
        shape("bell", (0, 9.2, 5.2), id="bell", size=2.6, swing=0),
        shape("bell", (-3.6, 10.4, 3.9), id="bell2", size=1.5, swing=0),
        shape("bell", (3.5, 10.9, 4.0), id="bell3", size=1.2, swing=0),
        shape("dais", (0, .3, FAR - 4.5), id="altar", radius=3.4, steps=3, rise=.26, stone="lime"),
        figure("saint", "sob/bld_shrine", (0, .85, FAR - 3.4), yaw=180, scale=.82),
        shape("candles", (-3.6, .75, FAR - 5.2), id="c1", count=40, radius=1.2, seed=1),
        shape("candles", (3.6, .75, FAR - 5.2), id="c2", count=40, radius=1.2, seed=2),
        shape("candles", (-6.2, .12, 21), id="c3", count=26, radius=.8, seed=3),
        shape("candles", (6.2, .12, 28), id="c4", count=26, radius=.8, seed=4),
        shape("candles", (-6.2, .12, 35), id="c5", count=26, radius=.8, seed=5),
        shape("rubble", (6.4, 0, 17), id="r1", radius=4.5, count=70, size=1.1, seed=3),
        shape("rubble", (-5.8, 0, 26), id="r2", radius=2.6, count=30, size=.7, seed=4),
        shape("rubble", (5, 0, 40), id="r3", radius=3, count=34, size=.8, seed=5),
        shape("rubble", (9.5, 0, -4), id="r4", radius=6, count=60, size=1.3, seed=6),
        fog("haze", [0, 8, FAR / 2], [30, 22, 70], 34, tile=[3, 1.4, 5]),
        fx("dust", "dust", [0, 0, 24], size=[15, 13, 46], count=700, grain=.035, color=[1, .85, .6], power=0),
    ]
    items += [shape("banner", (s * 7.1, 9.6, z), yaw=s * -90, id=f"ban{i}", width=2.2, height=5.4)
              for i, (s, z) in enumerate(((-1, 10.5), (-1, 24.5), (1, 31.5), (-1, 38.5)))]
    # shafts through the broken side: the sun's own light would need the game's shadow map to reach this far
    items += [spot(f"shaft{i}", [27, 31, z - 6], [-3.5, 0, z + 1.5], 0, GOLD, angle=9 + 2 * (i % 2), range=90, shadow=1024, vol=5, radius=.02)
              for i, z in enumerate((14, 21, 31, 38, 44))]
    # the rose window's own beam down the nave, and candle light
    items += [spot("rose", [0, HIGH * .8, FAR + 12], [0, 0, 20], 0, [1, .55, .35], angle=30, range=110, shadow=1024, vol=4, radius=.05),
              lamp("altar1", [-3.6, 2.1, FAR - 5.6], 0, range=26, flicker=1, shadow=512), lamp("altar2", [3.6, 2.1, FAR - 5.6], 0, range=26, flicker=1, shadow=512),
              lamp("side1", [-5.6, 1.5, 21], 0, range=16, flicker=1, shadow=512), lamp("side2", [5.6, 1.5, 28], 0, range=16, flicker=1, shadow=512),
              lamp("side3", [-5.6, 1.5, 35], 0, range=16, flicker=1, shadow=512),
              spot("key", [-6, 7, FAR - 12], [0, 1.8, FAR - 7], 0, GOLD, angle=34, range=40, shadow=1024, vol=.4),
              spot("rim", [5, 8, FAR - 1], [0, 1.6, FAR - 8], 0, PALE, angle=40, range=40, vol=.4)]
    return items


CANDLES = ("altar1", "altar2", "side1", "side2", "side3")


def light_cathedral(f, s, shafts, rose=0, candles=1.0, glass=0.0, warm=GOLD, t=0, key=5000, rim=7000):
    """steady light for a scene in the cathedral (s = the set's name)"""
    for i in range(5):
        f.key(f"{s}.shaft{i}.power", (t, shafts * (1 - .12 * i)))
        f.key(f"{s}.shaft{i}.color", (t, warm))
    f.key(f"{s}.rose.power", (t, rose))
    f.key(f"{s}.nave.glass", (t, glass))
    for n, c in enumerate(CANDLES):
        f.key(f"{s}.{c}.power", (t, candles * (1300 if n < 2 else 700)))
    f.key(f"{s}.dust.power", (t, 1 if shafts else .3))
    f.key(f"{s}.key.power", (t, key))
    f.key(f"{s}.rim.power", (t, rim))


def strike(id, at, size=9, color=(1.0, .62, .34), lamp_range=260):
    """a lance from orbit and the light of it; both wait for fall()"""
    return [fx(id, "strike", at, size=[size, 1, size], color=list(color), age=-1), lamp(id + "_l", [at[0], at[1] + 18, at[2]], 0, [1, .55, .28], range=lamp_range, radius=2)]


def fall(f, s, id, t, power=3000000, shake=1.0):
    power *= .08
    f.key(f"{s}.{id}.age", (0, -1), (max(.01, t - .01), -1), (t, 0), (t + 14, 14), lin=True)
    f.key(f"{s}.{id}_l.power", (0, 0), (max(.01, t - .02), 0), (t + .06, power), (t + 1.2, power * .7), (t + 2.2, power * .12), (t + 9, power * .03), (t + 14, 0))
    f.hit(t + .1, shake, .9)


def skyline(glass=5.0):
    """three quarters of a hive city around an open middle, to look down on from the south; "north" is the one that burns"""
    lit = [1, .72, .4]
    return [shape("hive", id="north", radius=170, inner=30, arc=136, count=64, height=84, seed=3, glass=glass, color=lit, stone="basalt"),
            shape("hive", yaw=-112, id="west", radius=130, inner=34, arc=88, count=26, height=52, ruin=.4, seed=4, glass=glass, color=lit, stone="basalt"),
            shape("hive", yaw=112, id="east", radius=130, inner=34, arc=88, count=26, height=56, ruin=.4, seed=5, glass=glass, color=lit, stone="basalt")]


def fleet(n=3, length=260):
    """Warships over the city; the set's origin is the point under them."""
    out = []
    for i in range(n):
        x, y, z = ((0, 0, 0), (-190, 60, 150), (210, 40, 240), (-60, 120, 420))[i]
        out += [shape("ship", (x, y, z), id=f"ship{i}", length=length * (1, .7, .8, .6)[i], glass=2.5, color=[1, .75, .45])]
    return out
