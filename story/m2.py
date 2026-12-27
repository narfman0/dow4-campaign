"""The Last Dawn, mission 2: The Dig. The sun crosses the whole sky; the ally's ranks change sides one by one."""
from m1 import *  # speakers and unit names

TAL, FORGE = "speaker_techpriest", "speaker_magosboss"
OD, VD = [2.2, 1.0, -9.6], [-1.6, 1.0, -11.2]
OSSD, VAELD = (OD, 0), (VD, 20)
SITE = [112, 410]


def lights(prefix, r, n, h, power=0, **more):
    """work lamps on masts around the shaft, all aimed at the slab"""
    return [spot(f"{prefix}{i}", ring_at(r, i * 360 / n + 30, h), ring_at(3, i * 360 / n + 200, .5), power, [1, .86, .62], angle=17, range=80, shadow=1024 if i % 2 == 0 else 0, vol=4, radius=.05, **more)
            for i in range(n)]


SETS = {
    "dig": {"at": SITE, "yaw": 0, "items": [
        shape("pit", (0, 0, 0), id="pit", radius=19, height=4.2, steps=3, stone="lime"),
        shape("seal", (0, .2, 0), id="seal", radius=9, glass=0, color=HELL, stone="basalt"),
        *[shape("obelisk", ring_at(14.2, a), yaw=a, id=f"ob{a}", height=10 + (a % 7), glass=0, color=HELL, stone="obsidian") for a in range(15, 360, 60)],
        shape("gantry", (0, 0, 3), id="crane", width=26, height=20, depth=9),
        shape("gantry", (-24, 0, 20), yaw=50, id="crane2", width=14, height=15, depth=7),
        shape("dais", (0, 0, -11), id="deck", radius=5, steps=2, rise=.4, stone="iron"),
        figure("shrine", "inq/bld_machine_shrine", (3, 0, 33), yaw=180, scale=1.35),
        shape("rubble", (-13, 0, -7), id="spoil", radius=6, count=80, size=1.2, seed=11, stone="basalt"),
        shape("rubble", (15, 0, -9), id="spoil2", radius=5, count=60, size=1.0, seed=12, stone="basalt"),
        shape("barricade", (-9, 0, -20), yaw=200, id="b1", width=12, seed=3), shape("barricade", (9, 0, -21), yaw=165, id="b2", width=10, seed=4),
        figure("ossian", "inq/chaplain", OD, 0, "idle_4_sword"), figure("vael", "inq/justicar", VD, 20, "idle_justicar_3", tint=RED),
        figure("squad", "inq/grey_knight", (0, 0, -19), 0, "idle_2", count=6, cols=3, gap=2.6, tint=RED, loose=.4),
        *lights("mast", 20, 6, 15), spot("key", [-3, 6, -4], [1, 2.4, -10], 0, GOLD, angle=40, range=30, shadow=1024, vol=.2), spot("rim", [6, 8, -18], [0, 2.4, -10.4], 0, [1, .6, .3], angle=40, range=40, vol=.2),
        spot("up", [0, .8, 0], [0, 14, 0], 0, HELL, angle=110, range=60, vol=3), lamp("under", [0, 2.2, 0], 0, HELL, range=40),
        fog("dustbank", [0, 5, 0], [90, 14, 90], 55, (1, .82, .6), tile=[4, .8, 4], drift=[.02, 0, -.03]),
        fx("grit", "dust", [0, 0, 0], size=[50, 14, 50], count=900, grain=.05, color=[1, .75, .45], power=1, speed=1.4), fx("sparks", "embers", [0, .5, 0], size=[16, 12, 16], count=380, grain=.06, color=HELL, power=0),
        fx("bolts", "bolts", [0, .6, 0], size=[24, 12, 24], count=5, color=[1, .45, .3], power=0),
        fx("eye", "disc", [0, .85, 0], size=[14, 0, 14], tex="vortex1", color=HELL, power=0, spin=14)]},
    # a line of sleeping war machines: the thing that is offered this time
    "sleepers": {"at": [-120, 268, -60], "yaw": 90, "items": [
        shape("nave", (0, 0, -24), id="hall", bays=9, bay=7, width=17, height=17, ruin=0, glass=0, stone="iron"),
        *[shape("gantry", (0, 0, z), id=f"rail{z}", width=15, height=12, depth=3) for z in (-8, 6, 18, 30)],
        *[figure(f"engine{i}", "inq/dreadnought", (x, 0, z), yaw=y) for i, (x, z, y) in enumerate(((-5, 0, 90), (5, 0, -90), (-5, 12, 90), (5, 12, -90), (-5, 24, 90), (5, 24, -90)))],
        figure("ossian", "inq/chaplain", (0, 0, 7), 180, "idle_1_sword"), figure("vael", "inq/justicar", (1.2, 0, 2.6), 0, "idle_justicar_1", tint=RED),
        *[lamp(f"eye{i}", [x * .62, 2.5, z], 0, HELL, range=12) for i, (x, z) in enumerate(((-5, 0), (5, 0), (-5, 12), (5, 12), (-5, 24), (5, 24)))],
        *[spot(f"roof{z}", [1.5, 11, z], [-.4, 0, z + 1], 0, PALE, angle=44, range=34, shadow=1024, vol=3) for z in (0, 12, 24)],
        spot("door", [0, 7, 44], [0, 0, 10], 0, ICE, angle=40, range=70, shadow=1024, vol=3), *[lamp(f"wall{z}{s}", [s * 7.6, 3.2, z], 0, [1, .5, .2], range=11, flicker=.3) for z in (-6, 6, 18, 30) for s in (-1, 1)],
        spot("key", [-2.4, 3.4, 3.6], [0, 1.8, 7], 0, GOLD, angle=36, range=16, shadow=1024, vol=.2), lamp("hand", [-.35, 1.5, 6.3], 0, HELL, range=9, shadow=512),
        fog("steam", [0, 3, 12], [26, 8, 60], 18, (.9, .92, 1)), fx("motes", "embers", [0, 0, 8], size=[8, 6, 26], count=200, grain=.04, color=HELL, power=0)]},
}


def dig():
    f = Film("dig", preset="Morning")
    f.pause(4)
    a = f.say(TAL, "Captain Vael. I am Enginseer Tal, of the part of this forge that still answers to its name.")
    b = f.say(TAL, "Kappa-Six dug for ore. Then, on the day your ships left dock, the shaft turned eleven degrees and they dug for nothing.", gap=1)
    c = f.say(VAEL, "They found nothing?", gap=1)
    d = f.say(TAL, "You misunderstand. It is what the reports say. One hundred and six pages. Depth: nothing. Mass: nothing. Object recovered: Nothing. With a capital letter, Captain.")
    e = f.say(OSSIAN, "It is a name.", gap=2)
    g = f.say(FORGE, "Captain. We were instructed to lift it out. We are almost finished being instructed.", gap=2)
    h = f.say(VAEL, "By whom, Magos?")
    i = f.say(FORGE, "By you. The order carries your seal. It is dated tomorrow.", gap=1)
    j = f.say(VAEL, "Close the shaft. All of it. Bring the walls down if you have to.", gap=3)
    f.pause(2)
    f.fades(3, 2)
    f.shot(0, [[-46, 24, -40], [-30, 17, -44], [-12, 12, -40]], [[0, 5, 4], [0, 5, 2], [0, 5, 0]], [46, 40], ease=.8)
    f.shot(a + 4, [[6.5, 1.1, -17], [3.5, 1.4, -17.5]], [[-3, 11, 6], [-2, 9, 6]], [52, 46])
    f.shot(b, [[3, 18.5, 3], [1, 17.5, 2]], [[0, 0, 0], [0, 0, 0]], [62, 50], roll=[0, 24], ease=.4)
    f.face(c, VAELD, dist=(2.8, 2.4), side=(.8, .6))
    f.shot(d, [[12, 2.6, -13], [7.5, 2.8, -15]], [[0, 2.4, -9], [-.4, 2.3, -10]], [42, 36], focus=-1)
    f.shot(d + 8, [[-7, .9, -5], [-5, 1.0, -4]], [[0, 1, 2], [0, 1.5, 3]], [40, 36])
    f.face(e - 1, OSSD, dist=(2.6, 1.9), side=(-.6, -.3), fov=(29, 25))
    f.shot(g, [[-7, 1.4, -3], [-5.4, 1.5, -.5]], [[0, 11, 3.5], [0, 9.5, 3.5]], [56, 48], shake=.03)
    f.over(h, VAELD, OSSD, back=1.6, side=-.8)
    f.shot(i, [[-1, 3.0, -7], [-1.2, 2.8, -8.2]], [[-1.6, 2.65, -11.2], [-1.6, 2.7, -11.2]], [32, 22], focus=-1, ease=.3)
    f.shot(j, [[-3.8, 2.0, -31], [-3.8, 6.5, -26]], [[0, 5, 0], [0, 3, 0]], [42, 46], ease=.7)
    f.hold(look_ev=9.0, look_fog=300, look_fogcolor=[1, .86, .66], look_sky=-.4, look_ambient=.6, look_bloom=.3, look_sat=2, look_con=16, sun_power=8200, sun_temp=4200, sun_vol=1.5)
    f.key("sun.yaw", (0, 205), (f.t, 236), lin=True); f.key("sun.high", (0, 22), (f.t, 36), lin=True)
    f.key("dig.key.power", (0, 14000)); f.key("dig.rim.power", (0, 26000)); f.key("dig.dustbank.power", (0, 1))
    f.key("dig.seal.glass", (0, 0), (e, 0), (e + 2, 9), (g, 2), (i, 3), (i + 1, 16), (j, 3))
    f.key("dig.crane.y", (0, 0)); f.key("dig.sparks.power", (0, 0), (e, 0), (e + 2, .8), (g, .2), (i + 1, 1))
    return f.done()


def quiet():
    f = Film("sleepers", preset="Afternoon")
    f.pause(3)
    a = f.say(VAEL, "Six engines. If they wake while we are in this passage, none of us leaves it.")
    b = f.say(OSSIAN, "They will not wake against us.", gap=1)
    c = f.say(OSSIAN, "I took a piece of the stone from the crypt. I meant to tell you. I found I kept meaning to.", gap=2)
    d = f.say(VAEL, "Put it down, Ossian.", gap=1)
    e = f.say(OSSIAN, "It is quiet, Captain. That is all it is. You have not heard quiet since you were a boy. I could give them some.", gap=1)
    g = f.say(BELLS, "...two...", 3, gap=1)
    h = f.say(OSSIAN, "Say no, and we fight them. I will not argue. I only want you to have been asked.", gap=1)
    f.pause(3)
    f.fades(2, 2)
    f.shot(0, [[0, 7.5, -20], [0, 3.4, -11]], [[0, 3, 12], [0, 2.4, 14]], [40, 36], ease=.8)
    f.shot(a + 2, [[-1.6, 1.0, 20], [-1.0, 1.1, 17]], [[-4.6, 3.0, 12], [-4.4, 3.2, 12]], [48, 44])
    f.face(b, ([0, 0, 7], 180), dist=(3.0, 2.4), side=(.9, .6))
    f.shot(c, [[1.4, 1.35, 4.3], [1.0, 1.45, 4.8]], [[-.3, 1.35, 6.6], [-.1, 1.6, 7]], [30, 27], focus=-1)
    f.face(d, ([1.2, 0, 2.6], 0), dist=(2.6, 2.2), side=(-.7, -.5))
    f.face(e, ([0, 0, 7], 180), dist=(2.4, 1.6), side=(-.5, -.1), fov=(29, 25), ease=.3)
    f.shot(g, [[0, 2.0, 27], [0, 2.4, 22]], [[0, 2.2, 7], [0, 2.2, 7]], [46, 40])
    f.over(h, ([1.2, 0, 2.6], 0), ([0, 0, 7], 180), back=1.8, side=.8)
    f.hold(look_reflect=.15, look_ev=6.0, look_fog=90, look_fogcolor=[.9, .92, 1], look_sky=-3, look_ambient=.25, look_vig=.36, sun_power=0)
    for z in (0, 12, 24):
        f.key(f"sleepers.roof{z}.power", (0, 3000), (g, 3000), (g + .5, 500), (h, 1600))
    f.key("sleepers.door.power", (0, 9000), (g, 9000), (g + .5, 1500), (h, 6000))
    for z in (-6, 6, 18, 30):
        for q in (-1, 1):
            f.key(f"sleepers.wall{z}{q}.power", (0, 420), (g, 420), (g + .3, 20), (h, 260))
    for n in range(6):
        f.key(f"sleepers.eye{n}.power", (0, 0), (g + .2 + n * .25, 0), (g + .5 + n * .25, 2600), (h + 6, 900))
    f.key("sleepers.key.power", (0, 1700)); f.key("sleepers.hand.power", (0, 0), (c, 0), (c + 2, 420), (g, 700), (g + .3, 2400), (h, 600)); f.key("sleepers.motes.power", (0, 0), (c, .2), (g, 1))
    f.hit(g + .2, .5)
    return f.done()


def under(gift):
    """The slab is bare. The sun goes down behind the crane, exactly behind it."""
    f = Film("dig", preset="Dusk", stay=True)
    f.pause(4)
    a = f.say(TAL, "The last shaft is closed, Captain. I sent a probe down the side before it fell. I wanted one honest measurement.")
    b = f.say(VAEL, "Tell me it is a tomb.", gap=1)
    c = f.say(TAL, "The carving is on the wrong face. The hinges, the wards, the warnings. They are all on the underneath.", gap=1)
    d = f.say(TAL, "It is a lid, Captain. But we are not standing on top of it.", gap=2)
    e = f.say(OSSIAN, "We are the thing it was meant to keep in.", gap=3)
    g = f.say(VAEL, "Who told you that?", gap=2)
    h = f.say(OSSIAN, "No one. I must have read it." if not gift else "The engines did. They dream, you know. I had no idea that they dreamed.", gap=2)
    i = f.say(BELLS, "...soon...", 4, gap=3)
    f.pause(4)
    f.fades(3, 3)
    f.shot(0, [[-4.4, 2.2, -40], [-4.0, 2.6, -29]], [[-.6, 8, 0], [-.4, 8.5, 4]], [34, 32], ease=.6, shake=.02)
    f.shot(a + 4, [[-16, 5.5, -9], [-13, 6.5, -4]], [[2, 1, -4], [2, 1, 0]], [46, 42])
    f.face(b, VAELD, dist=(2.7, 2.3), side=(.9, .7))
    f.shot(c, [[0, 1.9, -5.5], [0, 1.5, 2]], [[0, .4, 2], [0, .5, 9]], [52, 46], ease=.4)
    f.shot(d, [[9, 14, -14], [0, 19, -2]], [[0, 0, 0], [0, 0, 0]], [48, 56], roll=[0, 40], ease=.8)
    f.face(e - 1, OSSD, dist=(2.9, 2.1), side=(.8, .4), fov=(28, 25))
    f.over(g, OSSD, VAELD, back=1.5, side=-.7)
    f.face(h - 1, OSSD, dist=(2.2, 1.7), side=(-.7, -.4), fov=(27, 24))
    f.shot(i - 2, [[0, 2.4, -16], [0, 2.2, -13], [0, 8, -6]], [[0, 4, 0], [0, 2, 0], [0, 0, 1]], [40, 54], ease=.9)
    f.hold(look_fog=95, look_fogcolor=[1, .72, .45], look_sky=-.6, look_ambient=.45, look_bloom=.36, look_con=18, sun_yaw=180, sun_vol=1.8)
    f.key("look.ev", (0, 7.0), (c - .01, 7.0), (c, 8.0), (e - 1.01, 7.8), (e - 1, 6.6), (i, 6.5)); f.key("look.sat", (0, 8), (i, 14))
    f.key("sun.high", (0, 9), (f.t, 1.5), lin=True); f.key("sun.power", (0, 7600), (e, 4600), (i, 700)); f.key("sun.temp", (0, 2900), (i, 1900))
    for n in range(6):
        f.key(f"dig.mast{n}.power", (0, 0), (b + n * .7, 0), (b + n * .7 + .3, 130000), (i - .2, 130000), (i + n * .12, 0))
    f.key("dig.key.power", (0, 9000), (i, 3000)); f.key("dig.rim.power", (0, 22000), (i, 7000))
    f.key("dig.seal.glass", (0, .6), (c, 3), (d, 9), (e, 5), (i, 6), (i + 1, 26), (i + 5, 14)); f.key("dig.eye.power", (0, 0), (i, 0), (i + 3, 3))
    f.key("dig.up.power", (0, 0), (i, 0), (i + 1, 42000)); f.key("dig.under.power", (0, 0), (d, 700), (i, 1200), (i + 1, 9000)); f.key("dig.sparks.power", (0, 0), (d, .5), (i + 1, 1.4)); f.key("dig.bolts.power", (0, 0), (i, 0), (i + 1, 1))
    for n, a2 in enumerate(range(15, 360, 60)):
        f.key(f"dig.ob{a2}.glass", (0, 0), (i + .5 + n * .4, 0), (i + .9 + n * .4, 6))
    f.hit(i + .3, .8, 1.2)
    return f.done()


# ---------------------------------------------------------------- the mission
ADM = "unit_adm_"
VANG, RANG, SICAR, BREACH, DESTR, KAST, KASTF, ONAGER, PRIEST = (ADM + u for u in ("skivanguard_radium_default", "skiranger_galvrifle_default", "sicarian_blades_default", "katabreach_hvyarcrifle_default",
    "katadestroy_gravcannon_default", "kastelan_hvyphosphor", "kastelan_incencomb_default", "dunecrawler_eradicbeamer_default", "electropriest_gauntlets_default"))
ENGINES, SHAFT, FORGE_HQ = [-120, 268], [112, 330], [-94, 505]


def mission():
    return {
        "id": "DesertWasteland_DesertIndustries_LastDawn_m2", "canvas": "DesertWasteland_DesertIndustries_c04m10_Anomaly",
        "title": "The Last Dawn II: The Dig", "description": "A forge that dug for ore has turned its shaft eleven degrees and found Nothing.",
        "keepUnits": {"1": False, "2": True, "3": False}, "light": "Morning", "sun": 205, "startsWithCutscene": True, "nudge": 30, "testAt": 200,
        "removeActions": [19733, 19734, 19735, 19736, 23565, 23567, 23818],
        "resources": {"Requisition": 900.0, "Power": 200.0}, "sets": SETS,
        "start": {"hold": {"look.fog": 420, "look.fogcolor": [1, .9, .74], "sun.yaw": 205, "sun.high": 26, "sun.temp": 4800}},
        "cues": {
            # one long day: the sun moves the whole mission
            "noon": {"light": "Afternoon", "hold": {"sun.yaw": 262, "sun.high": 52, "sun.temp": 5600}, "seconds": 420},
            "late": {"hold": {"sun.yaw": 300, "sun.high": 17, "sun.temp": 3500, "look.fog": 300, "look.fogcolor": [1, .8, .55]}, "seconds": 260},
            "dusk": {"light": "Dusk", "hold": {"sun.yaw": 180, "sun.high": 9, "sun.temp": 2900, "look.fog": 220}, "seconds": 1}},
        "objectives": [
            {"id": "gate", "text": "Break into the forge with Tal's cohort", "start": True, "at": [-270, 272], "done": {"groupDead": "gate"}},
            {"id": "engines", "text": "Destroy the engines in the passage", "start": False, "at": ENGINES, "done": {"flag": "passage"}},
            {"id": "quiet", "text": "Or let Ossian quiet them: bring him to the engines", "level": "secondary", "start": False, "at": [-190, 270], "done": {"flag": "quieted"}},
            {"id": "shaft", "text": "Close the excavation", "start": False, "at": SHAFT, "done": {"groupDead": "shaft"}},
            {"id": "forge", "text": "Destroy the rogue forge", "start": False, "win": True, "at": FORGE_HQ, "done": {"flag": "won"}}],
        "events": [
            {"id": "base", "when": {"at": 0}, "do": [
                {"build": [["bdg_spm_hq_s1", -520, 425], ["bdg_spm_production1_s1", -540, 385]], "slot": 1}, {"ai": False, "slot": 2},
                {"spawn": [[CHAPLAIN, -490, 392]], "slot": 1, "group": "ossian"}, {"spawn": [[CAPTAIN, -495, 400], [INT, -500, 372], [ASS, -510, 360], [ERAD, -492, 365]], "slot": 1, "group": "first"},
                {"spawn": [[VANG, -470, 330], [RANG, -478, 322]], "slot": 3, "group": "tal1"}, {"spawn": [[VANG, -486, 330], [SICAR, -492, 320]], "slot": 3, "group": "tal2"}, {"spawn": [[BREACH, -476, 312], [ONAGER, -486, 308]], "slot": 3, "group": "tal3"},
                {"spawn": [[VANG, -270, 285], [RANG, -262, 262], [BREACH, -285, 270], [PRIEST, -275, 255]], "slot": 2, "group": "gate"},
                {"spawn": [[DESTR, 125, 340], [BREACH, 100, 345], [VANG, 135, 320], [RANG, 110, 350], [ONAGER, 150, 300]], "slot": 2, "group": "shaft"}, {"say": "dig"}]},
            {"id": "begin", "when": {"said": "dig"}, "do": [{"cue": "noon"}, {"order": "tal1", "attack": [-280, 272]}, {"order": "tal2", "attack": [-280, 280]}, {"order": "tal3", "attack": [-290, 270]}, {"on": "gate_dead"}, {"wait": 60}, {"on": "drones"}]},
            {"id": "drones", "when": {"every": 100}, "on": False, "do": [{"ping": [-230, 272]}, {"spawn": [[VANG, -215, 275], [PRIEST, -222, 268]], "slot": 2, "group": "drone", "attack": [-480, 300]}]},
            {"id": "gate_dead", "when": {"groupDead": "gate"}, "on": False, "do": [
                {"spawn": [[KAST, -120, 280], [KASTF, -110, 258], [KAST, -132, 256], [KASTF, -100, 276], [KAST, -145, 272], [KASTF, -90, 262]], "slot": 2, "group": "engines", "health": 55},
                {"wait": 4}, {"say": "first_turn"}, {"wait": 5}, {"possess": "tal1", "slot": 2}, {"wait": 14}, {"say": "quiet"}]},
            {"id": "offered", "when": {"said": "quiet"}, "do": [{"objective": "engines"}, {"objective": "quiet"}, {"on": "calm"}, {"on": "engines_dead"}, {"cue": "late"}]},
            {"id": "calm", "when": {"near": [-190, 270], "radius": 14, "by": "ossian"}, "on": False, "do": [{"set": "quieted"}, {"campaignFlag": "gift2"}, {"off": "engines_dead"}, {"shake": .4, "seconds": 2}, {"possess": "engines", "slot": 1}, {"say": "quieted"}, {"set": "passage"}, {"wait": 3}, {"call": "onward"}]},
            {"id": "engines_dead", "when": {"groupDead": "engines"}, "on": False, "do": [{"off": "calm"}, {"set": "passage"}, {"wait": 2}, {"call": "onward"}]},
            {"id": "onward", "when": {"called": True}, "do": [{"objective": "shaft"}, {"on": "shaft_dead"}, {"give": "Requisition", "amount": 500}, {"give": "Power", "amount": 250}, {"spawn": [[DREAD, -480, 330], [ERAD, -486, 320]], "slot": 1, "group": "second"},
                {"wait": 40}, {"say": "second_turn"}, {"wait": 4}, {"possess": "tal2", "slot": 2}]},
            {"id": "shaft_dead", "when": {"groupDead": "shaft"}, "on": False, "do": [{"objective": "forge"}, {"bombard": [[104, 330], [120, 345], [96, 350], [130, 325]], "every": 1, "as": "laser", "shake": .5}, {"say": "tal_stays"}, {"ai": True, "slot": 2}]},
            {"id": "forge_dead", "when": {"hqLost": 2}, "do": [{"off": "drones"}, {"wait": 3}, {"call": "end_a"}, {"call": "end_b"}]},
            {"id": "end_a", "when": {"called": True}, "if": [{"flag": "quieted", "is": False}], "do": [{"cue": "dusk"}, {"say": "under"}]},
            {"id": "end_b", "when": {"called": True}, "if": [{"flag": "quieted"}], "do": [{"cue": "dusk"}, {"say": "under_gift"}]},
            {"id": "fin", "when": {"said": "under"}, "do": [{"set": "won"}]}, {"id": "fin2", "when": {"said": "under_gift"}, "do": [{"set": "won"}]}],
        "dialogs": {
            "dig": dig(), "quiet": quiet(), "under": under(False), "under_gift": under(True),
            "first_turn": {"lines": [[TAL, "Maniple Three, hold your line. Maniple Three. Why are you turning round?", 5], [FORGE, "They have received a better instruction.", 3]]},
            "quieted": {"lines": [[BELLS, "...two...", 3], [TAL, "The engines are reporting to you, Captain. I did not authorise that. I do not know who did.", 6]]},
            "second_turn": {"lines": [[TAL, "Captain, I am losing them in order of rank. It is reading the lists from the bottom.", 5], [VAEL, "Where are you on the list, Enginseer?", 3], [TAL, "Near the top. It is a great comfort.", 4]]},
            "tal_stays": {"lines": [[TAL, "The shaft is closing. I have deleted my name from every list I can reach. Finish the forge, Captain, while I am still nobody.", 8]]}},
        "testPlay": [
            {"id": "t1", "when": {"said": "dig"}, "do": [{"spawn": [[DREAD, -470, 300], [DREAD, -476, 292], [ERAD, -470, 286], [DREAD, -482, 286], [DREAD, -464, 292]], "slot": 1, "group": "tp", "attack": [-275, 272]}]},
            {"id": "t2", "when": {"said": "quiet"}, "do": [{"spawn": [[DREAD, -250, 275], [DREAD, -258, 268], [ERAD, -262, 275], [DREAD, -266, 268], [DREAD, -255, 285], [ERAD, -270, 280]], "slot": 1, "group": "tq", "attack": ENGINES}, {"order": "tp", "attack": ENGINES}, {"on": "t3"}]},
            {"id": "t3", "when": {"every": 25}, "on": False, "do": [{"spawn": [[DREAD, -250, 275], [ERAD, -258, 268], [DREAD, -262, 280]], "slot": 1, "group": "tq", "attack": ENGINES}]},
            {"id": "t3b", "when": {"groupDead": "engines"}, "do": [{"off": "t3"}, {"wait": 3}, {"order": "tq", "attack": SHAFT}, {"on": "t4"}]},
            {"id": "t4", "when": {"every": 45}, "on": False, "do": [{"spawn": [[DREAD, 60, 275], [DREAD, 50, 268], [ERAD, 40, 275]], "slot": 1, "group": "tr", "attack": SHAFT}]},
            {"id": "t5", "when": {"said": "tal_stays"}, "do": [{"off": "t4"}, {"order": "tr", "attack": FORGE_HQ}, {"order": "tq", "attack": FORGE_HQ}, {"on": "t6"}]},
            {"id": "t6", "when": {"every": 40}, "on": False, "do": [{"spawn": [[DREAD, 40, 465], [DREAD, 50, 470], [ERAD, 45, 460]], "slot": 1, "group": "ts", "attack": FORGE_HQ}]}],
    }
