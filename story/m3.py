"""The Last Dawn, mission 3: Vespers. Dusk on the pilgrims' road; then the sky opens and it is night."""
from m2 import *

IDRIS, PRIEST3 = "speaker_intercessor_br", "speaker_governor"
O3, V3 = [1.0, 0, 6.5], [-1.4, 0, 4.4]
OSS3, VAEL3 = (O3, 215), (V3, 40)
OC, VC = [0, .1, 3.2], [1.9, .1, 1.0]   # by the last candle


def procession(rows=9, **more):
    """people with candles, walking towards the camera's end of the road; their lights walk with them"""
    return [figure("pilgrims", "csm/cultist", (0, 0, 30), 180, "idle_1", count=rows * 4, cols=4, gap=2.1, loose=.9, tint=[.30, .24, .18, .85], sway=.05, **more)]


ROAD = [
    *[shape("arch", (0, 0, z), id=f"arch{z}", width=11, height=13, depth=2.2, stone="lime") for z in range(-12, 61, 12)],
    *[figure(f"saint{z}{s}", "sob/bld_shrine", (s * 8.6, 0, z + 6), yaw=s * -90, scale=.75) for z in range(-12, 49, 12) for s in (-1, 1)],
    *[shape("candles", (s * 5.6, 0, z + 6), id=f"rc{z}{s}", count=34, radius=1.1, seed=z + 40 + s) for z in range(-12, 49, 12) for s in (-1, 1)],
    *[lamp(f"rl{z}{s}", [s * 5.0, 1.3, z + 6], 0, range=17, flicker=1, shadow=512 if z % 24 == 0 else 0) for z in range(-12, 49, 12) for s in (-1, 1)],
    shape("tower", (-17, 0, 30), id="belfry", size=8, height=36), shape("tower", (19, 0, 52), id="belfry2", size=7, height=30, ruin=.6),
    shape("barricade", (-8, 0, -20), id="b1", width=9, seed=5), shape("barricade", (8, 0, -20), id="b2", width=9, seed=6),
    shape("rubble", (13, 0, 40), id="r1", radius=7, count=80, size=1.3, seed=21),
    *[shape("banner", (s * 4.6, 9.4, z - 1.3), id=f"bn{z}{s}", width=1.8, height=4.6) for z in (0, 24, 48) for s in (-1, 1)],
    fog("dusk", [0, 4, 24], [70, 11, 110], 32, (1, .86, .72), tile=[4, .8, 6]),
    fx("motes", "dust", [0, 0, 20], size=[22, 9, 80], count=700, grain=.04, color=[1, .75, .45], power=1),
]

SETS = {
    "road": {"at": [-250, 252], "yaw": 100, "items": ROAD + procession() + [
        figure("ossian", "inq/chaplain", O3, 215, "idle_2_sword"), figure("vael", "inq/justicar", V3, 40, "idle_justicar_1", tint=RED),
        figure("preacher", "sob/confessor", (0, 0, 24), 180, "idle_2"),
        figure("squad", "inq/grey_knight", (0, 0, -14), 180, "idle_3", count=5, cols=5, gap=3, tint=RED, loose=.5),
        spot("key", [-4.5, 5, 1], [0, 1.7, 6], 0, [1, .62, .32], angle=44, range=30, shadow=1024, vol=.2), spot("rim", [5, 8, 14], [0, 1.7, 5.6], 0, PALE, angle=44, range=36, vol=.2),
        # the tear, far down the road and high up; its light falls the whole length of it
        fx("tear", "rift", [0, 46, 175], yaw=0, size=[60, 60, 1], color=[1, .2, .12], power=0),
        spot("glare", [0, 48, 150], [0, 0, 10], 0, [1, .16, .10], angle=46, range=420, shadow=2048, vol=3, radius=.3),
        fx("storm", "bolts", [0, 20, 150], size=[140, 60, 40], count=8, color=[1, .35, .4], power=0, grain=.7),
        fx("ash", "ash", [0, 0, 25], size=[60, 26, 100], count=900, grain=.07, color=[1, .32, .14], power=0, speed=2.2)]},
    # the outpost of the brother company, an hour's march forward
    "post": {"at": [-60, 88], "yaw": 100, "items": [
        *[shape("barricade", ring_at(9, a), yaw=a, id=f"w{a}", width=8, seed=a + 1) for a in range(-60, 61, 40)],
        shape("tower", (-13, 0, -4), id="keep", size=7, height=24, ruin=.7), shape("rubble", (10, 0, -3), id="r", radius=5, count=60, size=1.1, seed=31),
        figure("idris", "inq/grandmaster", (0, 0, 2), 0, "idle_01", tint=[.10, .16, .34, .85]), figure("company", "inq/grey_knight", (0, 0, 6.5), 0, "idle_1", count=7, cols=7, gap=2.5, loose=.7, tint=[.10, .16, .34, .85]),
        figure("shapes", "dae/bloodletter", (0, 0, 60), 180, "fb_idle_stand_01", count=28, cols=9, gap=3.4, loose=2.2), figure("changed", "csm/possessed", (0, 0, 5.5), 180, "idle_1", count=7, cols=7, gap=2.5, loose=.7, scale=1.1),
        shape("brazier", (-4.4, 0, -1), id="br"), *fire("flame", (-4.4, 1.7, -1), 1.6, 2.6, 0, 0),
        fx("tear", "rift", [0, 40, 130], size=[56, 56, 1], color=[1, .2, .12], power=0), spot("glare", [0, 44, 115], [0, 0, 0], 0, [1, .16, .10], angle=40, range=320, shadow=2048, vol=4, radius=.3),
        spot("key", [4.5, 4.6, 6.5], [0, 1.9, 2], 0, [1, .66, .36], angle=40, range=24, shadow=1024, vol=.2),
        spot("moon", [-24, 34, -20], [0, 0, 4], 0, ICE, angle=40, range=90, shadow=1024, vol=1.4),
        fog("bank", [0, 3, 30], [90, 9, 100], 13, (.9, .9, 1)), fx("sparks", "embers", [0, 0, 20], size=[50, 14, 60], count=500, grain=.07, color=[1, .25, .1], power=0)]},
    # a field chapel: one candle
    "vigil": {"at": [-420, -20], "yaw": 0, "items": [
        shape("arch", (0, 0, 8), id="a", width=6, height=8, depth=1.4), shape("arch", (0, 0, -4), id="a2", width=6, height=8, depth=1.4),
        shape("dais", (0, -.2, 5.6), id="step", radius=2.6, steps=2, rise=.22, stone="lime"), figure("saint", "sob/bld_shrine", (0, .2, 7), 180, scale=.6),
        shape("candles", (-.95, .25, 4.5), id="one", count=5, radius=.22, seed=5), lamp("one_l", [-.95, 1.0, 4.4], 0, FIRE, range=16, flicker=.7, shadow=1024),
        figure("ossian", "inq/chaplain", OC, 180, "idle_1_sword"), figure("vael", "inq/justicar", VC, 322, "idle_justicar_2", tint=RED),
        shape("rubble", (-5, 0, 2), id="r", radius=3, count=40, size=.9, seed=41), shape("banner", (2.6, 6, 7.4), id="bn"),
        spot("night", [14, 18, -10], [0, 0, 3], 0, [1, .22, .14], angle=30, range=60, shadow=1024, vol=3), spot("rim", [-5, 5, -3], [.5, 1.7, 2.4], 0, ICE, angle=44, range=20, vol=.2),
        fog("still", [0, 3, 2], [24, 8, 24], 24, (.95, .9, .9)), fx("motes", "dust", [0, 0, 2], size=[8, 5, 9], count=160, grain=.025, color=[1, .7, .4], power=1)]},
}


def candles(f, t, power, every=0.0, order=1):
    n = 0
    for z in (range(-12, 49, 12) if order > 0 else range(48, -13, -12)):
        for s in (-1, 1):
            f.key(f"road.rl{z}{s}.power", *([(0, 900), (t + n * every, 900), (t + n * every + .25, power)] if every else [(0, power)]))
        n += 1


def people(f, t=0, who=("pilgrims", "ossian", "vael", "preacher", "squad")):
    """between films the road is empty scenery; a film brings its people back"""
    for w in who:
        f.key(f"road.{w}.scale", (t, 1))


def vespers():
    f = Film("road", preset="Dusk")
    f.pause(4)
    a = f.say(PRIEST3, "Saint of the first lamp, keep the road. Saint of the last lamp, keep the door.")
    b = f.say(VAEL, "How many?", gap=1)
    c = f.say(OSSIAN, "Eleven thousand on this road. They have walked since the bells began. Nobody told them to. They say it is easier than lying awake.", gap=1)
    d = f.say(OSSIAN, "I was carried down a road like this. I was four years old. My mother gave me the candle, so that I would look at it and not at the sides.", gap=2)
    e = f.say(VAEL, "You never told me that.", gap=1)
    g = f.say(OSSIAN, "I had forgotten it. I should like to know who reminded me.", gap=1)
    h = f.say(IDRIS, "Vael, this is Idris. Fourth Company is on the ridge. I count no enemy at all. It is a beautiful evening.", gap=3)
    i = f.say(VAEL, "Hold there until the last of them is through. Then we all go home, brother.", gap=1)
    f.pause(3)
    f.fades(3, 2)
    f.shot(0, [[0, 11, -26], [0, 7, -18]], [[0, 3, 30], [0, 3, 26]], [40, 36], ease=.7)
    f.shot(a + 3, [[-4.4, .8, 20.5], [-3.6, .9, 19.5]], [[1, 1.7, 27], [1.2, 1.7, 27]], [38, 34], focus=-1)
    f.face(b, VAEL3, dist=(2.6, 2.3), side=(.9, .7))
    f.shot(c, [[7.6, 5.5, 36], [6.5, 4.8, 30]], [[-1, 1.4, 22], [-1, 1.4, 18]], [44, 40])
    f.face(c + 8, OSS3, dist=(3.0, 2.5), side=(-.9, -.6))
    f.shot(d + 3, [[-5.2, .55, 22.5], [-4.9, .6, 21.5]], [[-5.6, .5, 18.2], [-5.5, .6, 18]], [34, 28], focus=[4, 3.2])
    f.face(d + 10, OSS3, dist=(2.3, 1.8), side=(.7, .4), fov=(28, 25))
    f.over(e, OSS3, VAEL3, back=1.5, side=.8)
    f.face(g, OSS3, dist=(2.1, 1.7), side=(-.5, -.3), fov=(27, 24))
    f.shot(h, [[2.5, 1.7, -17], [1.5, 1.8, -16]], [[0, 6, 40], [0, 9, 60]], [36, 32])
    f.shot(i, [[0, 1.2, 33], [0, 2.2, 38]], [[0, 1.6, 10], [0, 2.4, 6]], [40, 36])
    f.hold(look_ev=6.9, look_fog=150, look_fogcolor=[1, .78, .58], look_sky=-.8, look_ambient=.4, look_bloom=.34, look_sat=4, sun_yaw=205, sun_high=8, sun_power=4200, sun_temp=2500, sun_vol=1.6)
    candles(f, 0, 3000)
    people(f)
    f.key("road.key.power", (0, 7500)); f.key("road.rim.power", (0, 9000)); f.key("road.pilgrims.z", (0, 6), (f.t, -6), lin=True)
    return f.done()


def opens():
    f = Film("post", "road", preset="Dusk")
    f.pause(3)
    a = f.say(IDRIS, "Vael. The stars are coming out early.")
    b = f.say(IDRIS, "They are very fine tonight. I did not know there were so many. I did not know they moved.", gap=1)
    c = f.say(VAEL, "Idris, there are no stars. You are looking at the ground. My auspex has you looking straight at the ground.", gap=2)
    d = f.say(IDRIS, "Yes.", 3, gap=2)
    e = f.say(IDRIS, "It opens downward. I always thought it would be the sky.", gap=1)
    g = f.say(VAEL, "Fall back. Fourth Company, fall back to the road. Idris!", gap=5)
    h = f.say(BELLS, "...three...", 4, gap=3)
    i = f.say(IDRIS, "We are coming, Vael. All of us. We are bringing friends.", gap=4)
    f.pause(4)
    f.fades(3, 2)
    N = e + 5   # night falls here
    f.shot(0, [[-7, 1.3, -8], [-5, 1.5, -6.5]], [[0, 2.4, 8], [0, 2.6, 12]], [42, 38])
    f.face(b, ([0, 0, 2], 0), dist=(3.2, 2.4), side=(1.0, .5), up=1.5, look=1.8)
    f.shot(c, [[0, 12, 14], [0, 16, 6]], [[0, 0, 4], [0, 0, 3]], [44, 50], roll=[0, 20])
    f.face(d - 1, ([0, 0, 2], 0), dist=(3.0, 2.3), side=(-.5, 0), up=1.7, look=2.0, fov=(27, 23))
    f.shot(N - 1, [[0, 1.4, -9], [0, 2.4, -14]], [[0, 9, 40], [0, 24, 80]], [40, 58], ease=.9)
    f.shot(g, [[0, 7.5, -20], [0, 5.5, -17]], [[0, 20, 100], [0, 24, 140]], [50, 46], **{"in": "road"})
    f.shot(h - 2, [[-3.4, .7, -2], [-2.8, .8, -1]], [[0, 1.8, 6.5], [0, 2.2, 6.5]], [40, 34], focus=-1)
    f.shot(h + 3, [[3.5, 1.2, 14], [2.5, 1.5, 12]], [[0, 4, 60], [0, 5, 60]], [32, 28])
    f.shot(i, [[0, 1.9, -4.5], [0, 1.7, -2.4]], [[0, 2.0, 6], [0, 2.0, 6]], [34, 26], focus=-1, ease=.3)
    f.light(N, "Night")
    f.hold(look_fog=130, look_bloom=.4, look_ambient=.35, look_con=18, sun_yaw=205, sun_vol=1.4)
    f.key("look.ev", (0, 6.9), (N - .1, 6.7), (N, 6.4), (h, 5.8)); f.key("look.fogcolor", (0, [1, .8, .62]), (N, [1, .5, .42])); f.key("look.sky", (0, -1), (N, -2.6)); f.key("look.sat", (0, 0), (N, 10), (i, 4))
    f.key("sun.power", (0, 3000), (N - 5, 2200), (N - .2, 10), (N, 4)); f.key("sun.high", (0, 6), (N, 1)); f.key("sun.temp", (0, 2400), (N - .1, 1800), (N, 9000))
    for s in ("post", "road"):
        f.key(f"{s}.tear.power", (0, 0), (N, 0), (N + .5, 1.5), (N + 3, 1)); f.key(f"{s}.glare.power", (0, 0), (N, 0), (N + .4, 9000000), (N + 2.5, 3200000))
    f.key("road.storm.power", (0, 0), (N, 0), (N + .5, 1)); f.key("road.ash.power", (0, 0), (N, 0), (N + 4, 1)); f.key("post.sparks.power", (0, 0), (N, 0), (N + 1, 1))
    f.key("post.moon.power", (0, 60000), (N, 60000), (N + 1, 26000)); f.key("post.flame.power", (0, .9), (h - .4, .9), (h, 0)); f.key("post.flame_l.power", (0, 3000), (h - .4, 3000), (h, 0))
    # his men are his men until the count; afterwards they are not
    f.key("post.changed.scale", (0, .001), (h - .01, .001), (h, 1)); f.key("post.company.scale", (0, 1), (h - .01, 1), (h, .001)); f.key("post.shapes.scale", (0, .001), (h - .01, .001), (h, 1)); f.key("post.idris.scale", (0, 1), (h - .01, 1), (h, .001))
    f.clip(i, "post.changed", "melee_1", .5)
    candles(f, N + .5, 0, every=.35, order=-1)
    people(f, 0, ("pilgrims", "squad"))
    f.key("post.key.power", (0, 9000), (N - .1, 9000), (N, 2600), (h - .01, 2600), (h, 0))
    f.hit(N + .1, 1.2, .9); f.hit(h, .6, .7)
    return f.done()


def vigil(gift):
    f = Film("vigil", preset="Night", stay=True)
    f.pause(4)
    a = f.say(VAEL, "Ten thousand four hundred reached the ships. You should be told that. You held the arch for an hour alone.")
    b = f.say(OSSIAN, "And Idris?", gap=1)
    c = f.say(VAEL, "I burned what came out of him.", gap=2)
    if gift:
        d = f.say(VAEL, "And our wounded stood up. All of them. I watched a man put his own arm back. What did you do on that road?", gap=2)
        e = f.say(OSSIAN, "I asked. That was all. I asked, and for the first time in two hundred years somebody answered me.", gap=2)
    else:
        d = f.say(VAEL, "You could have healed them. You said so. I saw your face when I refused.", gap=2)
        e = f.say(OSSIAN, "You were right to. I tell myself so every minute. It takes a minute each time.", gap=2)
    g = f.say(OSSIAN, "Do you know what I am for, Captain? I look into men and I find the crack. Two hundred years. I never once looked and found somebody looking back.", gap=2)
    h = f.say(VAEL, "There is one seal left. We go tonight. If you cannot walk beside me, say it now.", gap=2)
    i = f.say(OSSIAN, "I can always walk, brother. It is standing still that I find hard.", gap=2)
    j = f.say(BELLS, "...he is so tired...", 4, gap=4)
    f.pause(4)
    f.fades(3, 3)
    f.shot(0, [[1.8, 2.8, -8], [1.0, 2.2, -5]], [[0, 1.6, 4], [0, 1.6, 4]], [36, 33], focus=-1)
    f.face(a + 3, (VC, 322), dist=(2.4, 2.0), side=(.8, .5))
    f.shot(b, [[-.95, .75, 6.9], [-.8, .8, 6.6]], [[-.6, 1.2, 4], [0, 1.6, 3.2]], [40, 34], focus=[2.3, 3.5])
    f.over(c, (OC, 180), (VC, 322), back=1.4, side=.8)
    f.shot(d, [[-4.4, 1.2, .2], [-3.8, 1.3, .8]], [[.6, 1.6, 2.4], [.5, 1.6, 2.4]], [36, 33], focus=-1)
    f.face(e, ([0, .1, 3.2], 180), dist=(2.6, 2.1), side=(-1.0, -.7), fov=(29, 26))
    f.shot(g, [[-.4, 1.35, .9], [-.25, 1.55, 1.35]], [[0, 1.8, 3.2], [0, 1.85, 3.2]], [28, 23], focus=-1, ease=.3)
    f.shot(g + 10, [[-1.6, .55, 5.6], [-1.4, .55, 5.3]], [[-.95, .55, 4.5], [-.95, .6, 4.5]], [30, 24], focus=-1)
    f.face(h, (VC, 322), dist=(2.2, 1.8), side=(.4, .2), fov=(28, 25))
    f.over(i, (VC, 322), (OC, 180), back=1.6, side=-.8)
    f.shot(j - 2, [[0, 1.8, 0], [0, 2.4, -7]], [[-.3, 1.5, 4], [0, 1.9, 4]], [30, 34], ease=.8)
    f.hold(look_ev=4.4, look_fog=70, look_fogcolor=[1, .82, .78], look_sky=-3.4, look_ambient=.14, look_vig=.42, look_sat=-4, look_con=16, sun_power=1.2)
    f.key("vigil.one_l.power", (0, 900), (j, 900), (j + 1.5, 260), (f.t - 1, 8), (f.t, 0)); f.key("vigil.night.power", (0, 9000), (g, 9000), (j, 30000)); f.key("vigil.rim.power", (0, 1700))
    return f.done()


# ---------------------------------------------------------------- the mission: hold the road, west of the gap, against what comes from the east
BL, HORR, GRINDER, HOUND, FURY, THIRSTER = BOYZ, SHOOTA, DEFF, ORK + "squighogboy_standard_default", STORM, ORK + "warbossuniq_default"
HOLD, SHIPS, GAP, EAST = [-300, 220], [-650, 420], [-150, 110], [40, 90]


def wave(n, units, slot=2, at=EAST, to=HOLD, id="d"):
    return {"spawn": [[u, at[0] + (i % 3) * 8, at[1] + (i // 3) * 8] for i, u in enumerate(units)], "slot": slot, "group": f"{id}{n}", "attack": to}


def mission():
    people = [{"id": f"pilgrims{i}", "when": {"called": True}, "do": [
        {"spawn": [[GUARD, HOLD[0] + 25, HOLD[1] + 6]], "slot": 1, "group": f"people{i}"}, {"march": f"people{i}", "to": SHIPS}, {"wait": 100}, {"on": f"through{i}"}]} for i in range(5)]
    return {
        "id": "DesertWasteland_NoMansLand_LastDawn_m3", "canvas": "DesertWasteland_NoMansLand_c00m02_AngelsoftheEmperor",
        "title": "The Last Dawn III: Vespers", "description": "Eleven thousand people walk the pilgrims' road by candlelight. Hold it until the last of them is through.",
        "keepUnits": {"1": False, "2": False, "3": False}, "clearSlots": [2, 3], "slotPacks": {"2": "dae"}, "light": "Dusk", "sun": 205, "startsWithCutscene": True, "nudge": 40, "testAt": 200,
        "resources": {"Requisition": 1200.0, "Power": 300.0}, "sets": SETS,
        "start": {"show": ["road"], "hold": {"look.fog": 240, "look.fogcolor": [1, .8, .6], "sun.yaw": 205, "sun.high": 9, "sun.temp": 2700,
                                           **{f"road.rl{z}{s}.power": 1800 for z in range(-12, 49, 12) for s in (-1, 1)}, "road.pilgrims.scale": .001, "road.ossian.scale": .001, "road.vael.scale": .001, "road.preacher.scale": .001, "road.squad.scale": .001}},
        "cues": {
            "night": {"light": "Night", "hold": {"look.fog": 170, "look.fogcolor": [1, .5, .42], "look.ambient": .7, "sun.yaw": 140, "sun.high": 32, "sun.temp": 9000, "road.tear.power": 1, "road.storm.power": 1, "road.ash.power": .7, "road.glare.power": 2200000,
                                                 **{f"road.rl{z}{s}.power": 0 for z in range(-12, 49, 12) for s in (-1, 1)}}, "seconds": 1},
            "mercy": {"hold": {"look.tint": [1, .82, .62], "look.sat": 25}, "seconds": 2}, "cold": {"hold": {"look.tint": [.88, .92, 1], "look.sat": -12}, "seconds": 8}},
        "objectives": [
            {"id": "road", "text": "Hold the pilgrims' road until the last column is through", "start": True, "win": True, "at": HOLD, "done": {"flag": "won"}},
            {"id": "ridge", "text": "Find what is left of Fourth Company", "level": "secondary", "start": False, "at": GAP, "done": {"flag": "found"}},
            {"id": "prayer", "text": "Your men are dying. Bring Ossian to the shrine and let him pray, or do not", "level": "secondary", "start": False, "at": [-330, 250], "done": {"flag": "prayed"}}],
        "events": [
            {"id": "base", "when": {"at": 0}, "do": [
                {"build": [["bdg_spm_hq_s1", -450, 350], ["bdg_spm_production1_s1", -400, 375], ["bdg_spm_turretsmall_twinlastalon_s1", -262, 232], ["bdg_spm_turretsmall_twinlastalon_s1", -285, 205]], "slot": 1},
                {"spawn": [[CHAPLAIN, -318, 240]], "slot": 1, "group": "ossian"}, {"spawn": [[CAPTAIN, -310, 235], [INT, -290, 230], [INT, -280, 215], [ASS, -300, 210], [BLADE, -275, 225], [ERAD, -305, 222], [DREAD, -320, 220]], "slot": 1, "group": "first"},
                {"spawn": [[INT, -150, 112], [INT, -140, 104], [BLADE, -158, 120]], "slot": 3, "group": "idris"}, {"say": "vespers"}]},
            {"id": "begin", "when": {"said": "vespers"}, "do": [{"message": "The first columns are on the road", "seconds": 6}, {"call": "pilgrims0"}, {"wait": 45}, {"call": "pilgrims1"}, {"wait": 25}, {"say": "opens"}]},
            {"id": "dark", "when": {"said": "opens"}, "do": [
                {"cue": "night"}, {"turn": "idris", "into": [BL, BL, NOBZ], "slot": 2, "group": "changed", "attack": HOLD}, {"objective": "ridge"}, {"on": "found"}, {"say": "night"}, {"on": "small"},
                {"wait": 30}, {"call": "pilgrims2"}, wave(1, [BL, BL, HORR]), {"wait": 40}, wave(2, [BL, HOUND, HORR, BL]), {"call": "pilgrims3"}, {"wait": 30}, {"call": "offer"}, {"wait": 25}, wave(3, [BL, BL, GRINDER, HORR]), {"wait": 45},
                {"call": "pilgrims4"}, wave(4, [FURY, FURY, BL, BL, HORR, HOUND]), {"wait": 50}, wave(5, [GRINDER, BL, BL, NOBZ, HORR]), {"say": "last"}, {"wait": 55}, wave(6, [THIRSTER, BL, BL, NOBZ, NOBZ, GRINDER]), {"say": "big"}, {"wait": 75}, {"call": "through"}]},
            {"id": "small", "when": {"every": 35}, "on": False, "do": [{"spawn": [[BL, -90, 115], [HORR, -84, 108]], "slot": 2, "group": "small", "attack": HOLD}]},
            {"id": "found", "when": {"near": GAP, "radius": 20}, "on": False, "do": [{"set": "found"}, {"say": "found"}, {"give": "Requisition", "amount": 300}, {"spawn": [[INT, -165, 122]], "slot": 1, "group": "survivor"}]},
            {"id": "offer", "when": {"called": True}, "do": [{"objective": "prayer"}, {"on": "pray"}, {"say": "offer"}]},
            {"id": "pray", "when": {"near": [-335, 262], "radius": 12, "by": "ossian"}, "on": False, "do": [{"set": "prayed"}, {"campaignFlag": "gift3"}, {"cue": "mercy"}, {"heal": 1, "to": 100}, {"say": "prayed"}, {"wait": 8}, {"cue": "cold"}]},
            {"id": "through", "when": {"called": True}, "do": [{"off": "small"}, {"off": "pray"}, {"call": "end_a"}, {"call": "end_b"}]},
            {"id": "end_a", "when": {"called": True}, "if": [{"flag": "prayed", "is": False}], "do": [{"say": "vigil"}]}, {"id": "end_b", "when": {"called": True}, "if": [{"flag": "prayed"}], "do": [{"say": "vigil_gift"}]},
            {"id": "fin", "when": {"said": "vigil"}, "do": [{"set": "won"}]}, {"id": "fin2", "when": {"said": "vigil_gift"}, "do": [{"set": "won"}]},
            *people, *[{"id": f"through{i}", "when": {"called": True}, "on": False, "do": [{"kill": f"people{i}", "quietly": True}]} for i in range(5)]],
        "dialogs": {
            "vespers": vespers(), "opens": opens(), "vigil": vigil(False), "vigil_gift": vigil(True),
            "night": {"lines": [[VAEL, "Daemons on the road! Keep the people moving. Nobody looks up!", 5], [OSSIAN, "Four columns still to come, Captain. Two thousand in each.", 5]]},
            "found": {"lines": [[VAEL, "One left. He will not stop counting.", 4], [OSSIAN, "What number has he reached?", 3], [VAEL, "He only says three.", 4]]},
            "offer": {"lines": [[OSSIAN, "They are dying in rows, Captain. There is a shrine behind us. Let me ask for them.", 6], [VAEL, "Ask whom?", 3]]},
            "prayed": {"lines": [[BELLS, "...three...", 3], [OSSIAN, "Get up. All of you. It is all right. Get up.", 5]]},
            "last": {"lines": [[PRIEST3, "The last column, my lord! The last lamps! They are singing to keep the step!", 6]]},
            "big": {"lines": [[OSSIAN, "That one knows my name. Do not let it speak to me, Captain.", 6]]}},
        "testPlay": [{"id": "t1", "when": {"said": "opens"}, "do": [{"on": "t2"}]},
                     {"id": "t2", "when": {"every": 30}, "on": False, "do": [{"spawn": [[DREAD, -290, 225], [ERAD, -300, 230], [DREAD, -280, 215]], "slot": 1, "group": "tp", "attack": [-230, 180]}]}],
    }
