"""The Last Dawn, mission 5. The same streets as the first morning. The dawn that comes is not the sun."""
from m4 import *

PAD, HQ5 = [-415, -385], [-467, -380]
VR, MR = [-1.1, .12, 38.6], [2.0, .12, 36.6]          # in the ruin, where he stood with Ossian
VAELR, MARR = (VR, facing(VR, MR)), (MR, facing(MR, VR))
VP, MP = [-1.8, 0, -7.0], [1.6, 0, -6.2]              # at the ramp
VAELP, MARP = (VP, facing(VP, MP)), (MP, facing(MP, VP))
GUARDS = [.34, .30, .20, .8]


BLAZE = ((10, 84, 0), (-58, 66, 0), (66, 58, 0), (-20, 120, 8), (44, 112, 6))   # what a lance leaves


def blaze(f, *starts):
    """the struck quarter burns from then on"""
    for i, t in enumerate(starts):
        f.key(f"vista.blaze{i}.power", (0, 0), (max(.01, t), 0), (t + 3, 1)); f.key(f"vista.blaze{i}_l.power", (0, 0), (max(.01, t), 0), (t + 3, 260000))


def crowd(id, at, yaw, count, cols, **more):
    return figure(id, "csm/cultist", at, yaw, "idle_1", count=count, cols=cols, gap=1.7, loose=1.1, tint=[.30, .24, .18, 2], sway=.04, **more)


SETS = {
    "ruin": {"at": [-427, -54], "yaw": 0, "plot": [-20, 16, -22, 60], "items": cathedral(ruin=.8, burnt=True) + [
        figure("vael", "inq/justicar", VR, VAELR[1], "idle_justicar_2", tint=RED), figure("marek", "inq/inquisitor", MR, MARR[1], "idle_1", tint=GUARDS),
        crowd("sleepers", (-4.8, 0, 30), 0, 18, 3), crowd("sleepers2", (5, 0, 22), 0, 14, 3),
        *fire("f1", (7.8, 0, 26), 3.4, 5, 0, 0), *fire("f2", (-7.6, 0, 14), 2.8, 4, 0, 0), *fire("f3", (3.4, 0, 47), 2.4, 3.6, 0, 0),
        spot("burn", [34, 13, 26], [-4, 3, 32], 0, [1, .34, .12], angle=44, range=110, shadow=2048, vol=3, radius=.3), spot("burn2", [28, 9, 6], [-4, 6, 14], 0, [1, .28, .1], angle=40, range=80, shadow=1024, vol=3, radius=.3),
        fx("ash", "ash", [0, 0, 26], size=[24, 20, 56], count=600, grain=.06, color=[1, .5, .25], power=0, speed=1.4), fx("reek", "smoke", [9, 4, 28], size=[14, 26, 26], count=40, grain=9, color=[.35, .12, .06], power=0)]},
    # the city from the bell tower: what is about to be taken away
    "vista": {"at": [-259, -160, 0], "yaw": 45, "items": skyline() + [
        *[{**x, "at": [x["at"][0], x["at"][1] + 230, x["at"][2] + 120], "id": f"ship{i}"} for i, x in enumerate(fleet(4, 260))],
        *[y for i, (x, z, w) in enumerate(((6, 96, 13), (-64, 62, 11), (70, 44, 12), (-30, 10, 15), (34, -14, 14), (0, 40, 26))) for y in strike(f"s{i}", [x, 0, z], w)],
        *[fx(f"burn{i}", "fire", (x, 0, z), size=[9, 13, 9], power=0) for i, (x, z) in enumerate(((22, 70), (-44, 40), (52, 20), (-10, -20)))], *[lamp(f"burn{i}_l", [x, 10, z], 0, FIRE, range=70, flicker=1) for i, (x, z) in enumerate(((22, 70), (-44, 40), (52, 20), (-10, -20)))],
        *[y for i, (x, z, h) in enumerate(BLAZE) for y in (fx(f"blaze{i}", "fire", (x, h, z), size=[30, 44, 30], power=0, seed=80 + i), lamp(f"blaze{i}_l", [x, h + 26, z - 14], 0, [1, .36, .1], range=170, flicker=1, seed=90 + i))],
        fx("reek", "smoke", [0, 0, 30], size=[150, 70, 130], count=130, grain=26, color=[.45, .16, .08], power=0), fx("ash", "ash", [0, 10, -30], size=[120, 70, 120], count=900, grain=.14, color=[1, .5, .22], power=0, speed=3), fx("bolts", "bolts", [0, 0, 40], size=[150, 90, 120], count=6, color=[1, .2, .14], power=0, grain=.8),
        spot("sky", [-120, 170, -60], [0, 0, 30], 0, ICE, angle=60, range=420, shadow=2048, vol=1.4, radius=.2), fog("pall", [0, 12, 30], [320, 34, 320], 80, (1, .8, .7))]},
    # the landing field: one ramp, one lamp, more people than room
    "pad": {"at": PAD, "yaw": 20, "items": [
        shape("ship", (0, 9.5, 14), yaw=180, id="lander", length=46, glass=3, color=[1, .8, .5]), shape("gantry", (-13, 0, 6), yaw=90, id="g1", width=14, height=17, depth=5), shape("gantry", (13, 0, 8), yaw=90, id="g2", width=14, height=15, depth=5),
        shape("dais", (0, 0, 4), id="ramp", radius=6.5, steps=5, rise=.38, stone="iron"), shape("barricade", (-9, 0, -14), yaw=195, id="b1", width=10, seed=71), shape("barricade", (9, 0, -14), yaw=165, id="b2", width=10, seed=72),
        crowd("people", (0, 0, -9.5), 0, 48, 8), crowd("last", (-6.4, 0, 1), 60, 9, 3), figure("vael", "inq/justicar", VP, VAELP[1], "idle_justicar_1", tint=RED), figure("lordvael", "csm/lord", VP, 180, "idle_1"), figure("marek", "inq/inquisitor", MP, MARP[1], "idle_2", tint=GUARDS),
        figure("guard", "inq/storm_trooper", (0, 0, -15.5), 180, "idle_1", count=10, cols=10, gap=2.2, loose=.5, tint=GUARDS), figure("brothers", "inq/grey_knight", (-7, 0, -8), 150, "idle_3", count=4, cols=2, gap=2.4, loose=.5, tint=RED), figure("letters", "dae/bloodletter", (0, 0, -34), 0, "fb_idle_stand_01", count=22, cols=11, gap=3, loose=1.6),
        spot("door", [0, 7.5, 11], [0, .5, -5], 0, [1, .84, .58], angle=50, range=60, shadow=2048, vol=5, radius=.1), *[spot(f"flood{s}", [s * 13, 15, 3], [s * 2, 0, -9], 0, PALE, angle=34, range=50, shadow=1024, vol=3) for s in (-1, 1)],
        spot("key", [-.4, 3.6, -10.6], [0, 1.7, -6.6], 0, [1, .7, .42], angle=60, range=20, shadow=1024, vol=.2), spot("cityglow", [6, 20, -80], [0, 1, 0], 0, [1, .36, .12], angle=44, range=190, shadow=2048, vol=2.5, radius=.5),
        *strike("s0", [-20, 0, -120], 16), *strike("s1", [34, 0, -90], 14), *strike("s2", [-34, 0, -58], 13), *strike("s3", [14, 0, -46], 13), *strike("s4", [0, 0, -9], 18),
        fog("steam", [0, 2.4, 0], [50, 7, 50], 20, (1, .92, .84)), fx("sparks", "embers", [0, 0, -20], size=[60, 20, 60], count=500, grain=.08, color=FIRE, power=0), fx("ash", "ash", [0, 0, -8], size=[50, 22, 50], count=600, grain=.07, color=[1, .55, .3], power=0, speed=2), fx("tear", "rift", [0, 60, -170], yaw=180, size=[50, 50, 1], color=[1, .16, .08], power=0)]},
}
PEOPLE = ("vael", "lordvael", "marek", "people", "last", "guard", "brothers", "letters")


def back():
    f = Film("vista", "ruin", preset="Night")
    f.pause(6)
    a = f.say(MAREK, "Nineteen hours. I counted. Nineteen hours since we stood in this place and I told you my boys were singing.")
    b = f.say(MAREK, "Is it true, what the fleet says? About the dawn?", gap=2)
    c = f.say(VAEL, "Yes.", 3, gap=2)
    d = f.say(MAREK, "All of it?", 3, gap=1)
    e = f.say(VAEL, "They begin in the north-east. One district at a time, so that the ships can load. It will reach the landing field last. That is all the mercy I could find.", gap=1)
    g = f.say(MAREK, "My wife is in the Weavers' Ward. You gave it back to us this morning.", gap=3)
    h = f.say(VAEL, "Colonel, there is a place for you on the first ship.", gap=4)
    i = f.say(MAREK, "Then give it to somebody small, my lord. You can get three children in where I sit.", gap=2)
    j = f.say(VAEL, "I came here to save this city.", gap=3)
    k = f.say(MAREK, "I know. I was there. It was the best morning of my life.", gap=2)
    f.pause(5)
    f.fades(4, 2)
    f.shot(0, [[-20, 74, -120], [-8, 60, -92]], [[0, 34, 60], [0, 26, 60]], [46, 42], ease=.6)
    f.shot(a + 1, [[0, 1.4, 4], [0, 2.4, 15]], [[0, 6, 44], [0, 5, 44]], [44, 38], **{"in": "ruin"})
    f.over(b, VAELR, MARR, back=1.6, side=.8, **{"in": "ruin"})
    f.face(c - 1, VAELR, dist=(2.6, 2.2), side=(-.8, -.6), **{"in": "ruin"})
    f.shot(d, [[6.8, 1.2, 30.4], [5.4, 1.3, 31]], [[.6, 1.7, 37.4], [.5, 1.7, 37.4]], [36, 32], focus=-1, **{"in": "ruin"})
    f.shot(e + 3, [[40, 52, -78], [16, 58, -70]], [[0, 16, 40], [0, 14, 40]], [40, 38], ease=.7)
    f.shot(g, [[-6.8, 2.1, 27.2], [-6.4, 2.2, 28.6]], [[0, 1.4, 36], [1, 1.6, 36.6]], [38, 33], focus=9, **{"in": "ruin"})
    f.face(h - 2, MARR, dist=(2.4, 2.1), side=(.7, .5), look=1.5, up=1.5, **{"in": "ruin"})
    f.over(h + 2, MARR, VAELR, back=1.9, side=-1.25, up=2.0, fov=30, **{"in": "ruin"})
    f.face(i, MARR, dist=(2.1, 1.7), side=(-.5, -.3), look=1.55, up=1.5, fov=(28, 25), **{"in": "ruin"})
    f.shot(j - 1, [[-1.1, 1.0, 45.6], [-1.0, 1.4, 44.4]], [[-.8, 1.7, 38.6], [-.8, 1.8, 38.6]], [32, 28], focus=-1, **{"in": "ruin"})
    f.shot(k, [[0, 1.7, 31], [0, 5.5, 17], [0, 9.5, 8]], [[.4, 1.7, 38], [.2, 3, 40], [0, 6, 44]], [32, 46], ease=.7, **{"in": "ruin"})
    f.hold(look_fogcolor=[1, .62, .4], look_sky=-2.8, look_ambient=.28, look_bloom=.38, look_con=18, look_vig=.38, look_sat=0, sun_power=1.5, sun_yaw=120, sun_high=30)
    f.key("look.ev", (0, 5.4), (a + .99, 5.4), (a + 1, 6.8), (e + 2.99, 6.8), (e + 3, 5.8), (g - .01, 5.8), (g, 6.3)); f.key("look.fog", (0, 420), (a + .99, 420), (a + 1, 110), (e + 2.99, 110), (e + 3, 420), (g - .01, 420), (g, 110))
    f.key("ruin.burn.power", (0, 240000)); f.key("ruin.burn2.power", (0, 130000)); f.key("ruin.rose.power", (0, 26000)); f.key("ruin.rose.color", (0, [.5, .6, 1])); f.key("ruin.nave.glass", (0, .5)); f.key("ruin.nave.color", (0, [1, .4, .2])); f.key("ruin.key.power", (0, 1500)); f.key("ruin.rim.power", (0, 3000)); f.key("ruin.rim.color", (0, [1, .4, .16]))
    for q, w in (("f1", 15000), ("f2", 11000), ("f3", 7000)):
        f.key(f"ruin.{q}.power", (0, 1)); f.key(f"ruin.{q}_l.power", (0, w))
    f.key("ruin.altar1.power", (0, 500)); f.key("ruin.ash.power", (0, 1)); f.key("ruin.reek.power", (0, .8)); f.key("ruin.dust.power", (0, .4))
    city(f)
    return f.done()


def city(f, fires=1.0):
    f.key("vista.sky.power", (0, 9000000)); f.key("vista.reek.power", (0, .8 * fires)); f.key("vista.ash.power", (0, .8)); f.key("vista.bolts.power", (0, .8)); f.key("vista.pall.power", (0, 1))
    for i in range(4):
        f.key(f"vista.burn{i}.power", (0, fires)); f.key(f"vista.burn{i}_l.power", (0, 700000 * fires))


def lance():
    """The first district goes."""
    f = Film("vista", preset="Night")
    f.pause(3)
    a = f.say(VOX, "Fleet to surface. Batteries laid on the northern wards. Captain, there are still lights in the windows.")
    b = f.say(VAEL, "I know.", 3, gap=1)
    c = f.say(VOX, "Awaiting your mark.", 3, gap=1)
    d = f.say(VAEL, "Mark.", 2, gap=4)
    T0 = f.pause(3)
    f.pause(13)
    e = f.say(MAREK, "Emperor forgive us. It's beautiful.", gap=1)
    f.pause(4)
    f.fades(2, 2)
    f.shot(0, [[0, 160, -60], [0, 150, -40]], [[0, 300, 160], [0, 290, 170]], [44, 40], ease=.6)
    f.shot(a + 5, [[-30, 46, -74], [-22, 44, -60]], [[0, 32, 60], [0, 34, 60]], [36, 32])
    f.shot(c, [[10, 44, -8], [8, 45, -2]], [[2, 44, 80], [2, 47, 84]], [44, 38], ease=.5)
    f.shot(T0 - .8, [[-6, 34, -78], [-4, 38, -90]], [[4, 26, 80], [2, 32, 70]], [44, 52], ease=.3, shake=.25)
    f.shot(T0 + 5, [[34, 40, -36], [30, 48, -52]], [[-4, 40, 70], [-4, 42, 70]], [52, 48], shake=.2)
    f.shot(T0 + 10, [[0, 98, -120], [0, 120, -150]], [[0, 10, 50], [0, 0, 40]], [46, 50], shake=.1)
    f.hold(look_fog=460, look_fogcolor=[1, .74, .6], look_sky=-2.6, look_ambient=.3, look_bloom=.45, look_con=18, look_vig=.32, sun_power=1.5, sun_yaw=120, sun_high=30)
    f.key("look.ev", (0, 5.2), (T0, 5.2), (T0 + .1, 8.0), (T0 + 1.6, 6.5), (T0 + 9, 6.0), (f.end, 5.5)); f.key("look.sat", (0, -8), (T0, -14), (T0 + 1, 10))
    city(f, .7)
    blaze(f, T0 + .5, T0 + 3, T0 + 3.6, T0 + 6, T0 + 6.6)
    f.key("vista.north.glass", (0, 5), (T0, 5), (T0 + .3, .15))
    f.key("vista.north.color", (0, [1, .72, .4]), (T0, [1, .72, .4]), (T0 + .5, [1, .3, .1]))
    fall(f, "vista", "s0", T0, 9000000, 1.8); fall(f, "vista", "s1", T0 + 2.6, 7000000, 1.0); fall(f, "vista", "s2", T0 + 5.6, 8000000, 1.3)
    f.key("white", (0, 0), (T0, 0), (T0 + .08, .5), (T0 + .6, 0))
    return f.done()


def pad_light(f, t=0, full=1.0, lord=False, who=PEOPLE):
    f.hold(look_fog=80, look_fogcolor=[1, .62, .42], look_sky=-4.2, look_ambient=.28, look_bloom=.4, look_con=18, look_vig=.36, sun_power=1.4, sun_yaw=120, sun_high=30)
    f.key("pad.door.power", (0, 70000 * full)); f.key("pad.flood-1.power", (0, 42000 * full)); f.key("pad.flood1.power", (0, 42000 * full)); f.key("pad.key.power", (0, 2600)); f.key("pad.cityglow.power", (0, 520000)); f.key("pad.sparks.power", (0, .7)); f.key("pad.ash.power", (0, .8)); f.key("pad.steam.power", (0, 1))
    for w in PEOPLE:
        f.key(f"pad.{w}.scale", (0, 1 if w in who and w != ("vael" if lord else "lordvael") else .001))


def ships():
    f = Film("pad", preset="Night")
    f.pause(3)
    a = f.say(VOX, "That is the last transport down, Captain. There will not be another. The engines are cooked and so am I.")
    b = f.say(MAREK, "It holds two hundred. There are eleven hundred at the wire.", gap=1)
    c = f.say(VAEL, "Children first. Then whoever carries them.", gap=2)
    d = f.say(MAREK, "And your own men? I count four on the ramp.", gap=1)
    e = f.say(VAEL, "They are helping.", gap=2)
    g = f.say(MAREK, "My lord. If you took your armour off you would only weigh as much as three of them.", gap=3)
    h = f.say(VAEL, "Get them on the ship, Colonel.", gap=2)
    f.pause(3)
    f.fades(2, 2)
    f.shot(0, [[-20, 7, -22], [-13, 5, -20]], [[0, 5, 4], [0, 4, 4]], [48, 42], ease=.8)
    f.shot(a + 6, [[0, 3.2, 7.4], [0, 3.0, 5.6]], [[0, 1.2, -9], [0, 1.2, -10]], [50, 46])
    f.face(b, MARP, dist=(2.5, 2.1), side=(.8, .6), look=1.55, up=1.5)
    f.over(c, MARP, VAELP, back=2.0, side=-1.25, up=2.0, fov=30)
    f.shot(c + 4, [[5.6, 1.3, -10.6], [4.4, 1.3, -11.6]], [[-3, 1.2, -9.8], [-2.4, 1.2, -9.8]], [36, 33], focus=-1)
    f.face(e - 1, VAELP, dist=(2.4, 2.0), side=(-.6, -.4), fov=28)
    f.face(g - 1, MARP, dist=(2.2, 1.8), side=(-.6, -.4), look=1.55, up=1.5, fov=(28, 26))
    f.shot(h, [[-1.7, 1.8, -10.4], [-1.7, 2.6, -13]], [[-.6, 2.6, 2], [-.4, 4, 6]], [38, 46], ease=.7)
    pad_light(f, who=("vael", "marek", "people", "last", "guard", "brothers"))
    f.key("look.ev", (0, 6.9)); f.key("look.sat", (0, 6)); f.key("pad.people.z", (0, 0), (f.t, 1.6), lin=True)
    return f.done()


def finale(kind):
    """0: he leaves on the last ship; 1: he stays with it; 2: the bells have his voice"""
    f = Film("pad", "vista", preset="Night", stay=True)
    if kind == 0:
        f.pause(4)
        a = f.say(MAREK, "Ramp is closing, my lord. One place. I have been told to hit you if you argue.")
        b = f.say(VAEL, "Colonel Marek.", gap=2)
        c = f.say(MAREK, "Iosef. My name is Iosef. I'd like somebody to have it.", gap=1)
        d = f.say(VAEL, "I will have it written with the others. All that I know. It will be the first page.", gap=2)
        e = f.say(MAREK, "Go on, then. It's getting light.", gap=3)
        up = f.pause(8)
        g = f.say(VAEL, "Fleet. This is Vael. Finish it.", gap=1)
        T0 = f.pause(3)
        f.pause(12)
        h = f.say(VAEL, "Orison is not lost. I will not have it written so. It is finished. There is a difference, and it was forty million people.", gap=2)
        i = f.say(BELLS, "...", 3, gap=3)
        j = f.say(VAEL, "No. There is nothing there. I only thought that I heard bells.", gap=2)
    elif kind == 1:
        f.pause(4)
        a = f.say(MAREK, "Ramp is closing, my lord. There is a place.")
        b = f.say(VAEL, "I took things that were offered, Colonel. Each time it was to save somebody. I do not know what I would be carrying up there.", gap=2)
        c = f.say(MAREK, "You look all right to me.", gap=2)
        d = f.say(VAEL, "So did he.", 3, gap=1)
        e = f.say(MAREK, "Well. I wasn't going either. Budge up.", gap=4)
        up = f.pause(8)
        g = f.say(VAEL, "Fleet, this is Vael. New coordinates. Mine.", gap=1)
        T0 = f.pause(6)
        f.pause(3)
        h = i = j = None
    else:
        f.pause(4)
        a = f.say(MAREK, "Ramp is closing, my lord. My lord? You're standing in the way of it.")
        b = f.say(BELLS, "They are so loud, Colonel. All of them. Do you not find them loud?", gap=2)
        c = f.say(MAREK, "Captain. Your voice.", gap=2)
        d = f.say(VAEL, "I could make it quiet. For all of them. It has asked for nothing. It has never asked for anything.", gap=2)
        e = f.say(MAREK, "Pilot. Go. Go now! Leave him! Leave us!", gap=2)
        up = f.pause(7)
        g = f.say(MAREK, "Fleet, this is Marek, colonel, Orison Fourth. Your captain is standing on the landing field. Yes. That is what I'm telling you.", gap=1)
        h = f.say(VAEL, "Colonel. You could have asked me. I would have given you the word myself. I think I still would.", gap=3)
        T0 = f.pause(5)
        f.pause(3)
        i = j = None
    f.pause(4)
    f.fades(3, 3 if kind == 0 else .3, end=f.t + (3 if kind == 0 else 5))
    E = f.end
    vp = VAELP if kind < 2 else (VP, 180)
    f.shot(0, [[13, 6, -26], [8, 4, -21]], [[0, 5, 6], [0, 4.4, 6]], [48, 42], ease=.8, shake=.05)
    f.over(a + 1, vp, MARP, back=1.6, side=.8)
    f.face(b, VAELP if kind < 2 else (VP, facing(VP, MP)), dist=(2.6, 2.1), side=(-.7, -.4), fov=(30, 27))
    f.face(c, MARP, dist=(2.3, 1.9), side=(.6, .4), look=1.55, up=1.5, fov=(29, 26))
    if kind < 2:
        f.face(d, VAELP, dist=(2.2, 1.8), side=(.5, .3), fov=(28, 25))
    else:
        f.shot(d, [[-1.8, 1.3, -11], [-1.8, 1.5, -9.4]], [[-1.8, 2.0, -7], [-1.8, 2.0, -7]], [32, 26], focus=-1, ease=.3)
    f.shot(e, [[3.8, 1.6, -9.4], [3.4, 1.6, -9]], [[.4, 1.6, -6], [.3, 1.6, -6]], [34, 31], focus=-1)
    f.shot(up - 6, [[-5, 1.6, -18], [-4.4, 1.7, -19]], [[0, 8, 12], [0, 26, 14]], [48, 54], ease=.4, shake=.15)
    f.key("pad.lander.y", (0, 0), (up - 7, 0), (up - 3, 6), (up + 7, 240)); f.key("pad.lander.z", (0, 0), (up - 3, 0), (up + 7, 90)); f.key("pad.lander.pitch", (0, 0), (up - 3, 0), (up, -14))
    who = ["vael" if kind < 2 else "lordvael", "marek", "guard", "last"]
    pad_light(f, lord=kind == 2, who=[*who, "letters"] if kind else who)
    f.key("pad.door.power", (0, 70000), (up - 7, 70000), (up - 5, 9000), (up, 0)); f.key("look.ev", (0, 7.0), (up, 6.8))
    if kind == 0:
        f.key("pad.vael.scale", (0, 1), (e + 1, 1), (e + 1.01, .001))
        f.shot(g, [[0, 250, -110], [0, 262, -100]], [[0, 120, 40], [0, 100, 40]], [44, 42], **{"in": "vista"})
        f.shot(T0 - .5, [[0, 290, -190], [0, 340, -230]], [[0, 0, 40], [0, 0, 40]], [44, 50], **{"in": "vista"}, shake=.1)
        f.shot(T0 + 7, [[-120, 90, -100], [-140, 130, -130]], [[0, 20, 40], [0, 40, 40]], [48, 46], **{"in": "vista"}, shake=.08)
        f.shot(h, [[30, 420, -260], [0, 560, -320]], [[0, 60, 40], [0, 160, 200]], [46, 40], **{"in": "vista"}, ease=.6)
        f.light(g, "Dawn")
        city(f, 1)
        blaze(f, T0 + .5, T0 + 1.8, T0 + 3, T0 + 4.6, T0 + 5.6)
        for q, w in enumerate(("north", "east", "west")):
            f.key(f"vista.{w}.glass", (0, 5), (T0 + 2 * q, 5), (T0 + 2 * q + .3, .1))
        for q, (t, pw) in enumerate(((0, 9e6), (1.4, 8e6), (2.5, 8e6), (4.2, 9e6), (5.3, 9e6), (8, 3e7))):
            fall(f, "vista", f"s{q}", T0 + t, pw, 1.4 if q < 5 else 2.4)
        f.key("look.fog", (0, 90), (g - .01, 90), (g, 4000)); f.key("sun.yaw", (0, 120)); f.key("sun.high", (0, 30), (g - .01, 30), (g, 3), (E, 9)); f.key("sun.power", (0, 1.4), (g - .01, 1.4), (g, 1500), (E, 7000)); f.key("sun.temp", (0, 9000), (g - .01, 9000), (g, 2200), (E, 3400))
        f.key("look.ev", (0, 7.0), (g - .01, 6.6), (g, 4.6), (T0 + .3, 5.8), (h, 5.4), (E, 5.0)); f.key("look.sat", (0, 6), (T0, 10), (h, 0), (E, -20)); f.key("look.sky", (0, -4.2), (g - .01, -4.2), (g, -1), (E, 0))
        f.key("white", (0, 0), (T0 + 7.9, 0), (T0 + 8.05, 1), (T0 + 10, 0))
    else:
        f.shot(g, [[-1.0, 1.3, -11.4], [0, 1.4, -12.8]], [[0, 2.0, -6.6], [0, 2.2, -6.6]], [34, 32], focus=-1)
        if kind == 2:
            f.shot(h, [[-1.8, 1.7, -10.2], [-1.8, 1.8, -8.9]], [[-1.8, 2.05, -7], [-1.8, 2.1, -7]], [30, 22], focus=-1, ease=.3)
        W = T0 - 5
        f.shot(W, [[0, 2.6, 5.4], [0, 2.3, 1.6]], [[0, 4, -60], [0, 5, -60]], [44, 38], ease=.5, shake=.2)
        f.shot(T0 - .2, [[0, 1.0, -2.6], [0, .9, -3.2]], [[0, 7, -30], [0, 12, -30]], [48, 54], shake=.3)
        f.shot(E - 3.4, [[-.2, 1.7, -3.0], [-.2, 1.8, -3.5]], [[-.2, 1.75, -7], [-.2, 1.75, -7]], [34, 28], focus=-1, ease=.2, shake=.3)
        fall(f, "pad", "s0", W + .4, 9e6, .8); fall(f, "pad", "s1", W + 2.2, 7e6, 1.0); fall(f, "pad", "s2", W + 4.0, 6e6, 1.4); fall(f, "pad", "s3", T0 + 1.4, 6e6, 2.0); fall(f, "pad", "s4", E - .9, 3e7, 3.0)
        f.key("look.ev", (0, 7.0), (W, 6.8), (W + .6, 7.3), (E - 1, 7.9)); f.key("look.sat", (0, -4), (W, -8), (E, 14)); f.key("white", (0, 0), (E - .9, 0), (E - .5, 2.5), (E, 4)); f.key("black", (0, 1), (3, 0), (E, 0)); f.key("pad.cityglow.power", (0, 520000), (W, 700000), (E - 1, 3000000))
        f.key("pad.letters.scale", (0, .001), (up, .001), (up + .1, 1)); f.key("pad.letters.z", (0, 0), (up, 0), (T0, 7)); f.key("pad.tear.power", (0, .2))
        if kind == 2:
            f.key("pad.tear.power", (0, .2), (T0, .55)); f.key("pad.key.color", (0, [1, .7, .42]), (c, [1, .7, .42]), (d, [1, .26, .1]))
    return f.done()


# ---------------------------------------------------------------- the mission: the city is taken away from the north-east to the south-west
NE, NORTH, WARD5, EASTRD = [4, -63], [-259, -44], [-245, -236], [-155, -436]
FULL = [[54, 48], [54, -543], [-523, -543], [-523, 48]]


def burn(n, points, area, text):
    """one district: warned, struck, gone"""
    return [{"message": text, "seconds": 9}, {"ping": points[0]}, {"wait": 12}, {"cue": f"flash{n}"}, {"stratagem": "strat_spm_attack_orbitalbeam", "at": points[0], "slot": 1}, {"bombard": points, "every": 1, "as": "plasma", "shake": .7},
            {"wait": 1}, {"bombard": [points[0], points[-1]], "every": 1, "as": "void", "shake": 1.0}, {"wait": 2}, {"area": area}]


def people(n, at):
    return [{"spawn": [[GUARD, *at], [GUARD, at[0] + 8, at[1]]], "slot": 1, "group": f"column{n}"}, {"march": f"column{n}", "to": [PAD[0] + 16, PAD[1] - 8]}, {"ping": at}, {"on": f"aboard{n}"}]


def rush(n, units, at):
    return {"spawn": [[u, at[0] + (i % 4) * 8, at[1] + (i // 4) * 8] for i, u in enumerate(units)], "slot": 2, "group": f"rush{n}", "attack": PAD}


def mission():
    flash = {f"flash{n}": {"hold": {"look.tint": [1, .86 - .05 * n, .74 - .08 * n], "look.fogcolor": [1, .62, .42], "look.fog": 260 - 25 * n, "look.sat": 4 + 3 * n, "sun.temp": 6000 - 900 * n, "sun.power": 2 + 14 * n * n}, "seconds": 6} for n in range(1, 5)}
    return {
        "id": "HiveCity_Slums_LastDawn_m5", "canvas": "HiveCity_Slums_c04m02_Beachhead", "title": "The Last Dawn V: Last Dawn", "description": "The order is given. Hold the landing field while the city is taken away behind you.",
        "slotPacks": {"2": "dae"}, "keepUnits": {"1": False, "2": False, "3": False}, "clearSlots": [2, 3], "light": "Night", "sun": 120, "startsWithCutscene": True, "nudge": 40, "testAt": 200, "resources": {"Requisition": 1500.0, "Power": 500.0}, "sets": SETS,
        "start": {"hold": {"look.fog": 280, "look.fogcolor": [1, .7, .55], "look.sat": -4, "look.ambient": 1, "sun.yaw": 120}}, "cues": flash,
        "objectives": [
            {"id": "hold", "text": "Hold the landing field until the last transport is away", "start": True, "win": True, "at": PAD, "done": {"flag": "won"}},
            {"id": "load", "text": "Bring the columns to the ramp before their districts burn", "level": "secondary", "start": True, "at": PAD, "done": {"flag": "loaded"}}],
        "events": [
            *[{"id": f"count{n}", "when": {"at": 0}, "if": [{"campaignFlag": f"gift{n}"}], "do": [{"add": 1, "to": "gifts"}]} for n in range(1, 5)],
            {"id": "base", "when": {"at": 0}, "do": [
                {"build": [["bdg_spm_hq_s1", *HQ5], ["bdg_spm_production1_s1", -467, -455], ["bdg_spm_turretlarge_base_s1", -385, -352], ["bdg_spm_turretsmall_twinlastalon_s1", -372, -380], ["bdg_spm_turretsmall_twinlastalon_s1", -405, -338]], "slot": 1}, {"ai": False, "slot": 2},
                {"spawn": [[CAPTAIN, -405, -372], [DREAD, -388, -362], [BLADE, -396, -358], [INT, -380, -372], [INT, -400, -350], [ERAD, -392, -350]], "slot": 1, "group": "first"},
                {"spawn": [[TANK, -372, -398], [VET, -376, -388], [GUARD, -368, -384], [GUARD, -384, -340]], "slot": 1, "group": "marek"}, {"say": "back"}]},
            {"id": "begin", "when": {"said": "back"}, "do": [
                {"on": "small"}, *people(1, [-259, -150]), {"wait": 40}, rush(1, [BL, BL, HORR], WARD5), {"wait": 35}, {"say": "lance"}]},
            {"id": "ne", "when": {"said": "lance"}, "do": [
                *burn(1, [NE, [-35, -92], [-3, -124], [-83, -84]], [[-110, 48], [-110, -543], [-523, -543], [-523, 48]], "The north-east goes first"), *people(2, [-240, -236]), rush(2, [BL, BL, HORR, HOUND, GRINDER], NORTH), {"wait": 45},
                rush(3, [FURY, FURY, BL, HORR], EASTRD), {"wait": 40}, *burn(2, [NORTH, [-291, -12], [-219, -68], [-291, -76]], [[-110, -110], [-110, -543], [-523, -543], [-523, 10]], "The northern wards. Get everyone south of the square"),
                *people(3, [-411, -90]), rush(4, [BL, BL, NOBZ, HORR, HORR, GRINDER], WARD5), {"wait": 50}, {"say": "ships"}]},
            {"id": "south", "when": {"said": "ships"}, "do": [
                rush(5, [BL, BL, BL, NOBZ, HOUND, HOUND], EASTRD), {"wait": 40}, *burn(3, [[-427, -28], ALTAR, [-411, -76], [-459, -60], [-459, 4]], [[-110, -190], [-110, -543], [-523, -543], [-523, -190]], "The cathedral"), {"say": "cathedral"}, *people(4, [-240, -236]),
                {"wait": 30}, rush(6, [GRINDER, GRINDER, BL, BL, NOBZ, HORR], WARD5), {"wait": 45}, *burn(4, [WARD5, [-219, -250], [-262, -222], [-230, -270]], [[-300, -290], [-300, -543], [-523, -543], [-523, -290]], "The Weavers' Ward"), {"say": "ward5"},
                rush(7, [THIRSTER, BL, BL, NOBZ, NOBZ, GRINDER], [-315, -420]), {"wait": 60}, {"call": "close"}]},
            {"id": "small", "when": {"every": 32}, "on": False, "do": [{"spawn": [[BL, -315, -420], [HORR, -307, -428]], "slot": 2, "group": "small", "attack": PAD}]},
            *[{"id": f"aboard{n}", "when": {"near": PAD, "radius": 26, "by": f"column{n}"}, "on": False, "do": [{"kill": f"column{n}", "quietly": True}, {"add": 1, "to": "columns"}, {"say": f"aboard{n}"}, {"give": "Requisition", "amount": 300}, {"call": "enough"}]} for n in range(1, 5)],
            {"id": "enough", "when": {"called": True}, "if": [{"count": "columns", "atLeast": 3}], "do": [{"set": "loaded"}]},
            {"id": "close", "when": {"called": True}, "do": [{"off": "small"}, {"call": "end0"}, {"call": "end1"}, {"call": "end2"}]},
            {"id": "end0", "when": {"called": True}, "if": [{"count": "gifts", "below": 2}], "do": [{"say": "leaves"}]},
            {"id": "end1", "when": {"called": True}, "if": [{"count": "gifts", "atLeast": 2}, {"count": "gifts", "below": 4}], "do": [{"say": "stays"}]},
            {"id": "end2", "when": {"called": True}, "if": [{"count": "gifts", "atLeast": 4}], "do": [{"say": "falls"}]},
            *[{"id": f"fin_{n}", "when": {"said": n}, "do": [{"set": "won"}]} for n in ("leaves", "stays", "falls")]],
        "dialogs": {
            "back": back(), "lance": lance(), "ships": ships(), "leaves": finale(0), "stays": finale(1), "falls": finale(2),
            "aboard1": {"lines": [[MAREK, "First column is aboard! Go, go, turn her round!", 4]]}, "aboard2": {"lines": [[MAREK, "Second column! There's a girl here with a lamp. She says it's for the driver.", 5]]},
            "aboard3": {"lines": [[MAREK, "Third column. They carried the old ones the whole way.", 4]]}, "aboard4": {"lines": [[MAREK, "That's the Ward. That's all of them that came.", 4]]},
            "cathedral": {"lines": [[VAEL, "He looked up at that window the whole morning.", 5]]},
            "ward5": {"lines": [[MAREK, "That was my street.", 4], [VAEL, "Colonel.", 2], [MAREK, "Not now, my lord. They're coming.", 4]]}},
        "testPlay": [{"id": "t1", "when": {"said": "back"}, "do": [{"on": "t2"}]}, {"id": "t2", "when": {"every": 26}, "on": False, "do": [{"spawn": [[DREAD, -370, -370], [ERAD, -378, -360], [DREAD, -365, -385]], "slot": 1, "group": "tp", "attack": [-340, -400]}]}],
    }
