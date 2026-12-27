"""The Last Dawn, mission 4: The Shepherd. Night. A flock is counted, and there is one too many."""
from m3 import *

SEAL4, CAMP4, CHAOS_HQ, PIT = [-390, -321], [-492, 432], [-99, -383], [-191, 111]
OF, VF = [-1.7, 0, 2.4], [2.1, 0, 1.9]              # at the fire
OSSF, VAELF = (OF, facing(OF, [0, 0, -1])), (VF, facing(VF, OF))
OB, VB = [0, .75, 1.6], [2.0, 0, -15.2]              # on the seal; Vael at its edge
OSSB, VAELB = (OB, 180), (VB, facing(VB, OB))

# the basin of the last seal
BASIN = [
    shape("dais", (0, -.02, 0), id="floor", radius=36, steps=1, rise=.02, stone="basalt"),
    shape("pit", (0, 0, 0), id="pit", radius=31, height=7.5, steps=4, stone="basalt"),
    shape("seal", (0, .2, 0), id="seal", radius=13, glass=0, color=HELL, stone="obsidian"),
    *[shape("obelisk", ring_at(18.5, a), yaw=a, id=f"ob{n}", height=12 + 3 * (n % 3), glass=0, color=HELL, stone="obsidian") for n, a in enumerate((38, 76, 114, 146, 214, 246, 284, 322))],
    # the gate: three arches, one inside the other, and what will stand in them
    shape("arch", (0, 0, 24), id="gate", width=22, height=30, depth=4, stone="basalt"), shape("arch", (0, 0, 27.5), id="gate2", width=17, height=24, depth=3, stone="obsidian"),
    shape("tower", (-19, 0, 27), id="horn1", size=9, height=40, ruin=.35), shape("tower", (19, 0, 27), id="horn2", size=9, height=46, ruin=.5),
    shape("dais", (0, 0, 22), id="step", radius=9, steps=4, rise=.45, stone="basalt"),
    *[shape("brazier", ring_at(15, a), id=f"bz{a}") for a in (50, 130, 230, 310)], *[x for a in (50, 130, 230, 310) for x in fire(f"fl{a}", ring_at(15, a, 1.7), 1.8, 3.0, 0, 0)],
    *[shape("banner", (s * 13.4, 16, 21.6), id=f"bn{s}", width=3.4, height=11) for s in (-1, 1)],
    shape("rubble", (-24, 0, -6), id="r1", radius=6, count=80, size=1.4, seed=61, stone="basalt"), shape("rubble", (23, 0, 4), id="r2", radius=5, count=60, size=1.2, seed=62, stone="basalt"),
    figure("ossian", "inq/chaplain", OB, 180, "idle_2_sword"), figure("fallen", "csm/apostle", OB, 180, "idle_2"), figure("vael", "inq/justicar", VB, VAELB[1], "idle_justicar_1", tint=RED),
    figure("loyal", "inq/grey_knight", (4.5, 0, -19), -8, "idle_3", count=6, cols=3, gap=2.8, loose=.6, tint=RED),
    *[figure(f"lost{i}", "inq/grey_knight", p, facing(p, OB), "idle_2", tint=RED) for i, p in enumerate(([-3.4, 0, -16.6], [-5.9, 0, -15.6], [-7.9, 0, -13.8]))],
    *[figure(f"turned{i}", "csm/chaos_marine", p, 140, "idle_2") for i, p in enumerate(([-3.4, 0, -16.6], [-5.9, 0, -15.6], [-7.9, 0, -13.8]))],
    figure("choir", "csm/cultist", (0, 2.6, 0), 0, "idle_3", count=30, ring=25.5, arc=300, **{"from": 30}, loose=.6), figure("host", "csm/chaos_marine", (0, 0, 0), 0, "idle_1", count=16, ring=21.6, arc=250, **{"from": 235}, loose=.3),
    figure("thirster", "dae/bloodthirster", (0, 1.8, 24), 180, "idle_1", scale=2.1), spot("lkey", [-9, 6, -2], [0, 12, 16], 0, [1, .42, .2], angle=70, range=60, shadow=1024, vol=.1), spot("lrim", [12, 26, 27], [0, 13, 16], 0, [1, .24, .1], angle=70, range=50, vol=.3), figure("letters", "dae/bloodletter", (0, 1.8, 20), 180, "fb_idle_stand_02", count=8, cols=8, gap=2.6, loose=.8),
    fx("rift", "rift", [0, 14, 25.6], size=[13, 13, 1], color=[1, .16, .06], power=0), fx("eye", "disc", [0, 1.0, 0], size=[22, 0, 22], tex="vortex1", color=HELL, power=0, spin=20), fx("beam", "glow", [0, 34, 0], size=[7, 70, 1], tex="beam", color=[1, .3, .1], power=0),
    fx("bolts", "bolts", [0, .8, 0], size=[34, 26, 34], count=7, color=[1, .35, .2], power=0, grain=.4), fx("sparks", "embers", [0, .5, 0], size=[30, 24, 30], count=900, grain=.08, color=HELL, power=0),
    fx("ash", "ash", [0, 0, 0], size=[60, 26, 60], count=700, grain=.07, color=[1, .4, .2], power=0, speed=2), fx("smoke", "smoke", [0, 0, 22], size=[22, 26, 6], count=60, grain=10, color=[.5, .12, .05], power=0),
    spot("moon", [-16, 46, -26], [0, 0, 0], 0, ICE, angle=36, range=110, shadow=2048, vol=3.2, radius=.05), spot("moon2", [22, 44, -14], [2, 0, -14], 0, ICE, angle=20, range=90, shadow=1024, vol=2.4, radius=.05),
    spot("up", [0, .9, 0], [0, 20, 0], 0, HELL, angle=120, range=80, vol=1.2), lamp("core", [0, 3.4, 0], 0, HELL, range=60, shadow=1024, radius=.4),
    spot("gatelight", [0, 13, 31], [0, 1, -8], 0, [1, .2, .07], angle=62, range=110, shadow=2048, vol=2.2, radius=.4),
    spot("okey", [-3.2, 3.4, -3.4], [0, 2.4, 1.6], 0, GOLD, angle=38, range=18, shadow=1024, vol=.2), spot("vkey", [-1.6, 3.6, -11.4], [2.0, 1.7, -15.2], 0, GOLD, angle=38, range=18, shadow=1024, vol=.2), spot("vrim", [5, 6, -20], [1.6, 1.8, -15], 0, ICE, angle=46, range=26, vol=.2),
    spot("lostkey", [-1.5, 5, -10], [-5.8, 1.5, -15.4], 0, [1, .34, .13], angle=50, range=24, shadow=1024, vol=.2),
    fog("mist", [0, 3, 0], [80, 9, 80], 20, (.5, .56, .7), tile=[5, .8, 5]),
]

# what stays standing while the battle goes on: the same gate, down on the real ground
FIELD = [{**x, "snap": 1} for x in BASIN if x["id"] in ("gate", "gate2", "horn1", "horn2", *(f"ob{n}" for n in range(8)))] + [
    {**x, "at": [x["at"][0], x["at"][1] - 1, x["at"][2]]} for x in BASIN if x["id"] in ("rift", "bolts", "sparks", "ash", "smoke", "gatelight")] + [
    fx("ring", "disc", [0, 1.2, 0], size=[26, 0, 26], tex="runecircle_rgb", color=HELL, power=0, spin=3), lamp("core", [0, 5, 0], 0, HELL, range=60)]

SETS = {
    "field": {"at": SEAL4, "yaw": 180, "items": FIELD},
    # a sheepfold, or a chapel for shepherds: the last fire before the seal
    "fold": {"at": CAMP4, "yaw": 0, "items": [
        *[shape("arch", ring_at(9, a), yaw=a, id=f"a{a}", width=6.5, height=7.5, depth=1.5, stone="lime") for a in (-70, -24, 24, 70)], shape("tower", (-13, 0, 9), id="keep", size=6, height=19, ruin=.8),
        shape("rubble", (7.5, 0, -3.5), id="r", radius=3, count=50, size=.9, seed=51), shape("rubble", (-8.5, 0, -2), id="r2", radius=2.6, count=36, size=.8, seed=52), figure("saint", "sob/bld_shrine", (0, 0, 10.4), 180, scale=.6),
        shape("dais", (0, -.15, 0), id="hearth", radius=1.5, steps=1, rise=.25, stone="lime"), *fire("fire", (0, .15, 0), 1.9, 2.5, 1, 5200),
        figure("ossian", "inq/chaplain", OF, OSSF[1], "idle_1_sword"), figure("vael", "inq/justicar", VF, VAELF[1], "idle_justicar_2", tint=RED),
        figure("brothers", "inq/grey_knight", (0, 0, 0), 0, "idle_1", count=7, ring=5.4, arc=150, **{"from": 115}, loose=.4, tint=RED),
        spot("moon", [-15, 26, 14], [0, 0, 0], 0, ICE, angle=40, range=70, shadow=2048, vol=1.8, radius=.05), spot("orim", [-5, 5, 6.5], [-1.7, 1.8, 2.4], 0, ICE, angle=40, range=18, vol=.2),
        fog("damp", [0, 2, 0], [44, 6, 44], 22, (.9, .92, 1)), fx("sparks", "embers", [0, .6, 0], size=[3, 9, 3], count=90, grain=.05, color=FIRE, power=1)]},
    "basin": {"at": [*SEAL4, 1.7], "yaw": 180, "items": BASIN},
}


def fold():
    f = Film("fold", preset="Night")
    f.pause(4)
    a = f.say(OSSIAN, "There is a story they tell in the fold country. My mother's people. Shall I tell it?")
    b = f.say(VAEL, "You have never told a story in your life.", gap=1)
    c = f.say(OSSIAN, "A shepherd counts his flock at night. A hundred, every night, for forty years. He is a good shepherd. Nothing has ever got in.", gap=1)
    d = f.say(OSSIAN, "And one night he counts, and there are a hundred and one.", gap=2)
    e = f.say(VAEL, "A stray.", gap=2)
    g = f.say(OSSIAN, "He knows every one of them by its face. He goes along the wall with the lamp, and every face is one he knows. So he counts again. A hundred and one.", gap=1)
    h = f.say(VAEL, "What does he do?", gap=2)
    i = f.say(OSSIAN, "What shepherds do. He bars the gate, and he sits down in front of it with his knife, so that whatever is in there will not get out among the people.", gap=1)
    j = f.say(OSSIAN, "And in the morning they find him there. And there are a hundred sheep.", gap=2)
    k = f.say(VAEL, "I do not understand it.", gap=5)
    l = f.say(OSSIAN, "No. I never did either. I thought of it tonight, when I counted the men.", gap=2)
    f.pause(3)
    f.fades(3, 3)
    f.shot(0, [[-9, 9, -15], [-4, 5, -11]], [[0, 1.5, 2], [0, 1.6, 1]], [42, 36], ease=.8)
    f.face(a + 1, OSSF, dist=(2.9, 2.5), side=(1.1, .8))
    f.over(b, OSSF, VAELF, back=1.5, side=.8)
    f.shot(c, [[5.6, 1.4, -5.8], [4.0, 1.5, -6.6]], [[-1.4, 1.7, 2], [-1.4, 1.7, 2]], [34, 30], focus=-1)
    f.shot(c + 8, [[0, .5, -3.6], [0, .6, -2.8]], [[0, 1.3, 0], [0, 1.6, 0]], [38, 34], focus=[3.4, 2.8])
    f.face(d - 1, OSSF, dist=(2.3, 1.7), side=(.5, .2), fov=(28, 24))
    f.face(e, VAELF, dist=(2.5, 2.2), side=(-.7, -.5))
    # along the wall with the lamp, and every face is one he knows
    f.shot(g, [[-.6, 1.8, -1.9], [0, 1.8, -1.7], [.6, 1.8, -1.9]], [[4.9, 1.75, -2.3], [2.0, 1.75, -5.0], [-2.8, 1.75, -4.6], [-5.2, 1.75, -1.4]], [38, 38], focus=3.4, ease=.4)
    f.over(h, VAELF, OSSF, back=1.6, side=.8)
    f.face(i, OSSF, dist=(2.5, 1.9), side=(-.9, -.5), fov=(29, 26))
    f.shot(j, [[0, 1.6, 8.6], [0, 1.9, 7.4]], [[0, 1.6, 0], [0, 1.5, 0]], [40, 34], focus=[7, 6])
    f.shot(k - 4, [[-4.0, 1.3, -2.6], [-3.6, 1.35, -2.2]], [[1, 1.7, 1.4], [1, 1.7, 1.4]], [36, 33], focus=-1)
    f.face(l - 1, OSSF, dist=(2.2, 1.4), side=(.2, 0), fov=(27, 22), ease=.3)
    f.hold(look_ev=6.4, look_fog=80, look_fogcolor=[.9, .92, 1], look_sky=-2.6, look_ambient=.22, look_vig=.4, look_con=16, look_sat=-2, sun_power=1.4, sun_yaw=140, sun_high=32)
    f.key("fold.moon.power", (0, 26000)); f.key("fold.orim.power", (0, 1700)); f.key("fold.fire.power", (0, 1), (j, 1), (l, .7)); f.key("fold.fire_l.power", (0, 5200), (j, 5200), (l, 3000)); f.key("fold.damp.power", (0, 1))
    return f.done()


def fell(n):
    """n = gifts taken: so many of the brothers behind him are not brothers any more"""
    f = Film("basin", preset="Night")
    f.pause(5)
    a = f.say(VAEL, "That is the last one.")
    b = f.say(OSSIAN, "Yes. It is smaller than I had imagined. They always are.", gap=2)
    c = f.say(VAEL, "Seal it, Chaplain. Then we go home.", gap=1)
    d = f.say(OSSIAN, "On the first morning I asked you for one hour in which I found no rot in anyone. Do you remember? You gave it to me.", gap=3)
    e = f.say(OSSIAN, "I have been trying to get back into that hour ever since.", gap=1)
    g = f.say(VAEL, "Ossian. Come away from the stone.", gap=2)
    h = f.say(OSSIAN, "I counted us again on the way down. There is still one too many. I looked at every face, brother. And then I thought: who holds the lamp?", gap=2)
    i = f.say(VAEL, "Ossian!", 2, gap=1)
    j = f.say(BELLS, "...four...", 4, gap=2)
    k = f.say(OSSIAN, "Oh. It is so quiet.", gap=5)
    if n:
        l = f.say(OSSIAN, ("One gift, Captain. One of them is mine." if n == 1 else f"{'Two' if n == 2 else 'Three'} gifts, Captain. {'Two' if n == 2 else 'Three'} of your squads were paid for with them. Did you think that it kept no books?"), gap=2)
    else:
        l = f.say(OSSIAN, "And you gave it nothing. Not one stone. Have you any idea how lonely you made me?", gap=2)
    m = f.say(VAEL, "Blood Ravens! That is not our brother! To me!", gap=3)
    o = f.say(OSSIAN, "Come in, then. The gate is open. It was only ever barred from this side.", gap=1)
    f.pause(7)
    f.fades(3, 2)
    open_ = i + 1.6
    f.shot(0, [[0, 22, -52], [0, 13, -38], [2, 5, -26]], [[0, 6, 10], [0, 5, 8], [0, 3, 0]], [48, 40], ease=.8)
    f.face(a, VAELB, dist=(3.0, 2.6), side=(-1.0, -.8))
    f.shot(b, [[-5.6, .9, -4.6], [-4.4, 1.2, -4.2]], [[0, 2.4, 1.6], [0, 2.6, 1.6]], [36, 32], focus=-1)
    f.shot(c + 1, [[13, 17, -12], [8, 20, -6]], [[0, 0, 0], [0, 0, 1]], [48, 44], roll=[0, 14])
    f.face(d - 1, OSSB, dist=(3.0, 2.4), side=(-.9, -.6), fov=(30, 27))
    f.shot(d + 9, [[4.3, 2.5, -18.0], [4.0, 2.45, -17.4]], [[.5, 2.1, 1.6], [.4, 2.1, 1.6]], [26, 22], focus=19)
    f.face(e, OSSB, dist=(2.2, 1.7), side=(.4, .2), fov=(27, 24))
    f.face(g, VAELB, dist=(2.3, 1.9), side=(.7, .5), fov=28)
    f.shot(h, [[0, 1.5, 7.6], [0, 1.9, 5.0]], [[.6, 2.3, -15], [.6, 2.4, -15]], [34, 30], focus=[5.6, 3.2])
    f.face(h + 8, OSSB, dist=(1.9, 1.25), side=(0, 0), up=1.75, look=1.85, fov=(26, 20), ease=.2)
    # it opens
    f.shot(i, [[0, 1.0, -9], [0, .8, -11], [0, 1.4, -17]], [[0, 3, 1], [0, 8, 10], [0, 13, 24]], [44, 62], ease=.5, shake=.3)
    f.shot(j + 1, [[-24, 9, -13], [-17, 13, -20]], [[0, 9, 14], [0, 9, 14]], [58, 52], shake=.2)
    f.shot(k - 3, [[-1.3, .95, -3.6], [-.8, 1.1, -2.6]], [[0, 2.7, 1.6], [0, 3.0, 1.6]], [40, 34], focus=-1)
    f.shot(k + 1, [[1.6, 2.2, -1.6], [1.0, 2.5, -1.0]], [[0, 3.1, 1.6], [0, 3.2, 1.6]], [34, 28], focus=-1)
    if n:
        f.shot(l + 1, [[1.2, 1.8, -17.4], [.2, 1.8, -17.0]], [[-4.6, 1.7, -16.0], [-6.4, 1.7, -15.2]], [44, 38], focus=-1)
    else:
        f.shot(l + 3, [[4.4, 1.3, -11.6], [3.6, 1.4, -11.8]], [[2.2, 1.9, -15.2], [2.6, 1.9, -15.6]], [36, 30], focus=-1)
    f.face(m, VAELB, dist=(2.6, 2.0), side=(-.5, -.2), up=1.3, fov=(32, 28), shake=.12)
    f.shot(o, [[4.6, 1.6, -9], [3.6, 1.4, -4]], [[0, 7.5, 22], [0, 11, 20]], [56, 52], ease=.4, shake=.1)
    f.shot(f.t - 6, [[5, 2.6, -21], [3, 7, -27], [0, 15, -40]], [[0, 10, 14], [0, 10, 14], [0, 10, 12]], [54, 52], ease=.6, shake=.1)
    T = f.t
    f.hold(look_bloom=.42, look_reflect=.12, look_con=20, look_vig=.36, sun_power=1.2, sun_yaw=140, sun_high=30, look_sky=-3)
    f.key("look.ev", (0, 5.6), (h + 7.99, 5.8), (h + 8, 7.6), (i, 8.2), (open_, 8.6), (open_ + 3, 8.0), (l + .99, 8.0), (l + 1, 7.0), (T, 6.8)); f.key("basin.mist.power", (0, 1), (open_, 1), (open_ + 2, .3)); f.key("look.fog", (0, 150), (open_, 150), (open_ + 2, 260)); f.key("basin.lkey.power", (0, 0), (m + 1, 0), (o + 3, 60000)); f.key("basin.lrim.power", (0, 0), (m, 0), (o, 160000)); f.key("look.fogcolor", (0, [.86, .9, 1]), (open_, [.86, .9, 1]), (open_ + 1, [1, .52, .4]))
    f.key("look.sat", (0, -14), (i, -18), (open_ + .5, 12)); f.key("look.ambient", (0, .22), (open_, .22), (open_ + 1, .4)); f.key("look.chroma", (0, 0), (open_, 0), (open_ + .1, .8), (open_ + 4, .15))
    f.key("basin.moon.power", (0, 26000), (i, 24000), (open_, 4000)); f.key("basin.moon2.power", (0, 14000), (open_, 9000), (open_ + 1, 3000))
    f.key("basin.okey.power", (0, 1500), (h, 1300), (i, 500), (open_, 0)); f.key("basin.lostkey.power", (0, 0), (open_, 0), (open_ + 3, 15000)); f.key("basin.vkey.power", (0, 2600), (open_, 2200), (open_ + 1, 5200)); f.key("basin.vkey.color", (0, GOLD), (open_, GOLD), (open_ + .5, [1, .36, .14])); f.key("basin.vrim.power", (0, 3000), (T, 6000))
    f.key("basin.seal.glass", (0, .08), (d, .4), (h, 1.4), (i, 2.4), (open_, 9), (open_ + 4, 5)); f.key("basin.up.power", (0, 0), (d, 300), (h, 500), (open_ - .1, 1500), (open_, 60000), (open_ + 3, 24000)); f.key("basin.core.power", (0, 0), (h, 160), (open_, 22000), (open_ + 3, 6000))
    f.key("basin.eye.power", (0, 0), (open_, 0), (open_ + 1, 4)); f.key("basin.beam.power", (0, 0), (open_ - .1, 0), (open_, 7), (open_ + 5, 5), (open_ + 9, 0))
    f.key("basin.gatelight.power", (0, 0), (open_ + .8, 0), (open_ + 1.4, 500000), (open_ + 4, 240000), (o, 300000)); f.key("basin.rift.power", (0, 0), (open_ + .8, 0), (open_ + 1.4, .9), (open_ + 4, .6))
    f.key("basin.bolts.power", (0, 0), (open_, 0), (open_ + .1, 1)); f.key("basin.sparks.power", (0, 0), (h, .15), (open_, .3), (open_ + 1, 1)); f.key("basin.ash.power", (0, 0), (open_ + 2, 0), (open_ + 6, 1)); f.key("basin.smoke.power", (0, 0), (open_ + 2, 0), (open_ + 5, 1))
    for q in range(8):
        f.key(f"basin.ob{q}.glass", (0, 0), (h + q, 0), (h + q + .5, 2), (open_, 3), (open_ + .5, 8))
    for q in (50, 130, 230, 310):
        f.key(f"basin.fl{q}.power", (0, 0), (open_ + 1, 0), (open_ + 1.5, 1.4), (T, 1)); f.key(f"basin.fl{q}_l.power", (0, 0), (open_ + 1, 0), (open_ + 1.5, 6000))
    hide, show = (lambda w, t: f.key(f"basin.{w}.scale", (0, 1), (t - .01, 1), (t, .001))), (lambda w, t: f.key(f"basin.{w}.scale", (0, .001), (t - .01, .001), (t, 1)))
    hide("ossian", j + 1); show("fallen", j + 1); show("choir", j); show("host", j); show("letters", o - .5)
    f.key("basin.fallen.y", (0, 0), (k, 0), (k + 5, 1.1))
    f.key("basin.thirster.scale", (0, .001), (m - .01, .001), (m, .9), (o + 4, 1)); f.key("basin.thirster.y", (0, -15), (m, -15), (o + 5, 0), (o + 8, 0), (o + 9, -1.6)); f.key("basin.thirster.z", (0, 5), (m, 5), (o + 5, 0), (T, -9))
    f.clip(o + 5, "basin.thirster", "melee_1", .8, False)
    for q in range(3):
        if q < n:
            hide(f"lost{q}", l + 2 + q * 1.1); show(f"turned{q}", l + 2 + q * 1.1); f.hit(l + 2 + q * 1.1, .25, .3)
        else:
            f.key(f"basin.turned{q}.scale", (0, .001))
    f.hit(open_, 1.6, 1.6); f.hit(j, .7, .8); f.hit(o + 5.4, 1.1, 1.0)
    return f.done()


def order(gift):
    """After the battle. The word is said here."""
    f = Film("basin", preset="Night", stay=True)
    f.pause(5)
    if gift:
        a = f.say(OSSIAN, "You took my hand. I knew you would. You could never leave a man on the ground.")
        b = f.say(VAEL, "They stopped. All of them. I only wanted it to stop.", gap=2)
        c = f.say(OSSIAN, "It has, brother. Listen. When did you last hear nothing at all?", gap=1)
    else:
        a = f.say(OSSIAN, "Captain? Is it morning?")
        b = f.say(VAEL, "Not yet.", gap=2)
        c = f.say(OSSIAN, "I barred the gate. I think I did. Will you look? I cannot turn my head.", gap=2)
    d = f.say(VAEL, "It is barred, Ossian. You did well. There are a hundred.", gap=3) if not gift else f.say(VAEL, "Sleep now, Ossian. I will count them for you.", gap=3)
    e = f.say(VOX, "Captain, this is the fleet. The thing has gone out of the basin and into the city. It is in the wells. It is in the bells. What are your orders?", gap=6)
    g = f.say(VAEL, "How many are still on the surface?", gap=3)
    h = f.say(VOX, "Thirty-nine million, my lord. We can lift perhaps six thousand.", gap=2)
    i = f.say(VAEL, "Then lift six thousand.", gap=4)
    j = f.say(VOX, "And after that, my lord? I need the word. It has to be said aloud, for the record.", gap=2)
    k = f.say(VAEL, "Exterminatus.", 4, gap=5)
    if gift:
        f.say(BELLS, "...yes...", 3, gap=1)
    f.pause(4)
    f.fades(4, 1.2)
    low, L = [2.6, 0, -4.4], (0, 0, 0)
    f.shot(0, [[-3, 24, -36], [-1, 14, -24]], [[0, 1, 0], [.6, 1, -1]], [44, 38], ease=.8)
    f.shot(a + 1, [[-3.4, 1.15, -4.2], [-2.9, 1.25, -3.8]], [[.2, 1.0, 1.4], [.3, 1.05, 1.6]], [36, 33], focus=-1)  # the stone's surface is at .75
    f.face(b, (low, facing(low, L)), dist=(2.6, 2.2), side=(.8, .6), up=1.3)
    f.shot(c + 1, [[4.4, 2.6, -6.6], [4.0, 2.5, -6.2]], [[0, .8, .8], [0, .8, .8]], [34, 31], focus=-1)
    f.shot(d, [[-3.4, 1.1, .4], [-2.6, 1.3, -.4]], [[2.4, 1.9, -4.4], [2.4, 1.9, -4.4]], [32, 28], focus=-1)
    f.shot(e - 5, [[0, 3, -14], [0, 5, -18]], [[0, 9, 24], [0, 13, 24]], [40, 46], ease=.7)
    f.shot(e + 5, [[5.6, 1.5, -8.6], [5.0, 1.6, -8.2]], [[2.6, 1.9, -4.4], [2.6, 2.0, -4.4]], [32, 29], focus=-1)
    f.shot(g + 2, [[6.6, 1.5, -10.0], [5.8, 1.6, -9.4]], [[2.4, 1.8, -4.4], [2.4, 1.8, -4.4]], [28, 25], focus=-1)
    f.shot(i - 2, [[2.6, 1.6, .6], [2.6, 1.7, -.4]], [[2.6, 1.85, -4.4], [2.6, 1.85, -4.4]], [28, 25], focus=-1)
    f.shot(j, [[2.6, 24, -5], [2.6, 17, -4.6]], [[2.6, 0, -4.3], [2.6, 0, -4.3]], [46, 40], roll=[0, 10])
    f.shot(k - 4, [[2.2, 1.7, -1.6], [2.5, 1.82, -2.55]], [[2.6, 1.8, -4.4], [2.6, 1.84, -4.4]], [28, 20], focus=-1, ease=.2)
    T = f.end
    f.hold(look_reflect=.1, look_fog=60, look_fogcolor=[1, .7, .62], look_sky=-3, look_ambient=.2, look_vig=.42, look_con=18, look_sat=-18, sun_power=1.2, sun_yaw=140)
    f.key("look.ev", (0, 5.5), (T, 5.5)); f.key("black", (0, 1), (4, 0), (k + 3, 0), (k + 3.1, 1)) if not gift else None
    f.key("basin.moon.power", (0, 20000), (k, 12000)); f.key("basin.moon2.power", (0, 9000)); f.key("basin.vrim.power", (0, 0)); f.key("basin.seal.glass", (0, .35), (d, .06), (k - 1, .06), (k, 2.6 if gift else .3)); f.key("basin.core.power", (0, 700), (d, 200), (k - 1, 200), (k, 5200 if gift else 300))
    f.key("basin.gatelight.power", (0, 26000), (e, 9000)); f.key("basin.okey.power", (0, 900), (d, 300), (T, 300)); f.key("basin.okey.az", (0, -5)); f.key("basin.okey.ax", (0, 1.4)); f.key("basin.ash.power", (0, .8)); f.key("basin.smoke.power", (0, .5)); f.key("basin.sparks.power", (0, .12))
    for w in ("ossian", "lost0", "lost1", "lost2", "turned0", "turned1", "turned2", "choir", "host", "letters", "thirster"):
        f.key(f"basin.{w}.scale", (0, .001))
    # he lies on the stone; Vael kneels nowhere, he stands
    f.key("basin.fallen.pitch", (0, 0)); f.clip(0, "basin.fallen", "die_1", 3, False); f.key("basin.fallen.x", (0, 0)); f.key("basin.vael.x", (0, low[0] - VB[0])); f.key("basin.vael.z", (0, low[2] - VB[2])); f.key("basin.vael.yaw", (0, facing(low, L) - VAELB[1]), (e - 4, facing(low, L) - VAELB[1]), (e - 2, facing(low, [2.6, 0, 10]) - VAELB[1]))
    for q in (50, 130, 230, 310):
        f.key(f"basin.fl{q}.power", (0, .5)); f.key(f"basin.fl{q}_l.power", (0, 1700))
    return f.done()


# ---------------------------------------------------------------- the mission
def mission():
    squads = [("alpha", INT, [-398, -291], [INT, BLADE]), ("beta", ASS, [-386, -288], [ASS, ASS]), ("gamma", INT, [-374, -292], [INT, ERAD])]
    fallen = [{"id": f"gift_{n + 1}", "when": {"called": True}, "if": [{"count": "gifts", "atLeast": n + 1}], "do": [{"turn": g, "into": into, "slot": 4, "group": f"lost_{g}", "attack": [-382, -278]}]} for n, (g, _, _, into) in enumerate(squads)]
    return {
        "id": "DesertWasteland_DesertIndustries_LastDawn_m4", "canvas": "DesertWasteland_DesertIndustries_c04m12_WaaaghNoMore",
        "title": "The Last Dawn IV: The Shepherd", "description": "One seal is left. Walk Ossian down to it, and count your men on the way.",
        "slotPacks": {"2": "dae", "4": "csm"}, "clearSlots": [3], "keepUnits": {"1": False, "2": False, "4": False}, "removeActions": [95, 96, 97, 107, 108, 109, 110, 111],
        "replace": {"101": "bdg_spm_listeningpost_s1", "102": "bdg_spm_listeningpost_s3", "104": "bdg_spm_listeningpost_s3", "106": "bdg_spm_hq_s1", "112": "bdg_spm_turretlarge_base_s1", "113": "bdg_spm_production2_s1", "115": "bdg_spm_production1_s1", "365": "bdg_spm_production3_s1"},
        "light": "Night", "sun": 140, "startsWithCutscene": True, "nudge": 40, "testAt": 200, "resources": {"Requisition": 1200.0, "Power": 400.0}, "sets": SETS,
        "start": {"hold": {"look.fog": 230, "look.fogcolor": [.86, .9, 1], "look.sat": -10, "look.ambient": .9}},
        "cues": {
            "opened": {"show": ["field"], "hold": {"look.fog": 190, "look.fogcolor": [1, .55, .42], "look.sat": 6, "field.rift.power": .45, "field.gatelight.power": 300000, "field.core.power": 9000, "field.ring.power": 3, "field.bolts.power": .8,
                                                  "field.sparks.power": 1, "field.ash.power": .8, "field.smoke.power": .8, **{f"field.ob{q}.glass": 7 for q in range(8)}}, "seconds": 0},
            "hush": {"hold": {"look.sat": -70, "look.tint": [.86, .9, 1], "field.bolts.power": 0, "field.sparks.power": .1}, "seconds": 3},
            "shut": {"hold": {"field.rift.power": 0, "field.gatelight.power": 0, "field.bolts.power": 0, "field.ring.power": .3, "field.core.power": 500}, "seconds": 4}},
        "objectives": [
            {"id": "escort", "text": "Bring Ossian to the last seal", "start": True, "at": SEAL4, "done": {"flag": "arrived"}},
            {"id": "gate", "text": "Kill what came through the gate. Its master cannot stay without them", "start": False, "at": SEAL4, "done": {"flag": "gate_done"}},
            {"id": "hand", "text": "Or take Ossian's hand: Captain Vael alone, onto the seal", "level": "secondary", "start": False, "at": SEAL4, "done": {"flag": "taken"}},
            {"id": "camp", "text": "Destroy the traitors' stronghold", "start": False, "win": True, "at": CHAOS_HQ, "done": {"flag": "won"}}],
        "events": [
            {"id": "count1", "when": {"at": 0}, "if": [{"campaignFlag": "gift1"}], "do": [{"add": 1, "to": "gifts"}]}, {"id": "count2", "when": {"at": 0}, "if": [{"campaignFlag": "gift2"}], "do": [{"add": 1, "to": "gifts"}]}, {"id": "count3", "when": {"at": 0}, "if": [{"campaignFlag": "gift3"}], "do": [{"add": 1, "to": "gifts"}]},
            {"id": "base", "when": {"at": 0}, "do": [{"ai": False, "slot": 2}, {"ai": False, "slot": 4},
                {"spawn": [[CAPTAIN, -478, 372]], "slot": 1, "group": "vael"}, {"spawn": [[CHAPLAIN, -470, 374]], "slot": 1, "group": "ossian"}, {"spawn": [[DREAD, -486, 362], [BLADE, -470, 360]], "slot": 1, "group": "first"},
                *[{"spawn": [[u, -492 + 12 * i, 350]], "slot": 1, "group": g} for i, (g, u, _, _) in enumerate(squads)],
                {"spawn": [[BL, -470, 220], [HORR, -460, 212], [BL, -478, 205]], "slot": 2, "group": "road1"}, {"spawn": [[BL, -440, 110], [BL, -432, 118], [GRINDER, -424, 108], [HORR, -450, 102]], "slot": 2, "group": "road2"},
                {"spawn": [[INT, -492, -56], [ASS, -500, -66], [INT, -505, -80], [BLADE, -488, -84]], "slot": 4, "group": "road3"}, {"say": "fold"}]},
            {"id": "begin", "when": {"said": "fold"}, "do": [{"message": "South, through the dark. Keep Ossian alive", "seconds": 8}, {"on": "hunters"}]},
            {"id": "hunters", "when": {"every": 80}, "on": False, "do": [{"spawn": [[BL, -400, 110], [HORR, -392, 116]], "slot": 2, "group": "hunt", "attack": [-478, 372]}]},
            {"id": "walk1", "when": {"near": [-470, 210], "radius": 26, "by": "ossian"}, "do": [{"say": "walk1"}]}, {"id": "walk2", "when": {"near": [-430, 100], "radius": 30, "by": "ossian"}, "do": [{"say": "walk2"}]}, {"id": "walk3", "when": {"near": [-500, -80], "radius": 28, "by": "ossian"}, "do": [{"say": "walk3"}]},
            {"id": "arrive", "when": {"near": SEAL4, "radius": 26, "by": "ossian"}, "do": [{"set": "arrived"}, {"off": "hunters"}, {"call": "fall0"}, {"call": "fall1"}, {"call": "fall2"}, {"call": "fall3"}]},
            *[{"id": f"fall{n}", "when": {"called": True}, "if": [{"count": "gifts", "is": n}], "do": [{"say": f"fell{n}"}]} for n in range(4)],
            *[{"id": f"after{n}", "when": {"said": f"fell{n}"}, "do": [{"call": "opened"}]} for n in range(4)],
            {"id": "opened", "when": {"called": True}, "do": [{"cue": "opened"}, {"shake": .8, "seconds": 3}, {"turn": "ossian", "into": [CHAPLAIN], "slot": 4, "group": "traitor"},
                {"call": "gift_1"}, {"call": "gift_2"}, {"call": "gift_3"}, {"spawn": [[THIRSTER, -390, -334]], "slot": 2, "group": "lord", "attack": [-390, -298]}, {"spawn": [[BL, -382, -332], [BL, -398, -332], [HORR, -374, -328], [GRINDER, -406, -328], [NOBZ, -390, -327], [NOBZ, -378, -334]], "slot": 2, "group": "through", "attack": [-390, -293]},
                {"objective": "gate"}, {"spawn": [[DREAD, -412, -278], [ERAD, -404, -274], [INT, -396, -276], [BLADE, -388, -273]], "slot": 1, "group": "relief"}, {"wait": 6}, {"on": "pour"}, {"on": "gate_dead"}, {"wait": 30}, {"say": "hand"}, {"objective": "hand"}, {"on": "hand"}]},
            {"id": "pour", "when": {"every": 28}, "on": False, "do": [{"spawn": [[BL, -382, -334], [HORR, -398, -334]], "slot": 2, "group": "pour", "attack": [-390, -288]}]},
            {"id": "hand", "when": {"near": SEAL4, "radius": 11, "by": "vael"}, "on": False, "do": [{"set": "taken"}, {"campaignFlag": "gift4"}, {"off": "gate_dead"}, {"off": "pour"}, {"cue": "hush"}, {"shake": .3, "seconds": 4}, {"say": "taken"}, {"wait": 4}, {"killAll": "units", "slot": 2}, {"killAll": "units", "slot": 4}, {"set": "gate_done"}, {"wait": 5}, {"say": "order_gift"}]},
            {"id": "gate_dead", "when": {"groupDead": "through"}, "on": False, "do": [{"kill": "lord"}, {"off": "pour"}, {"off": "hand"}, {"cue": "shut"}, {"set": "gate_done"}, {"objective": "camp"}, {"say": "after"}, {"ai": True, "slot": 4}, {"give": "Requisition", "amount": 800}, {"give": "Power", "amount": 400}]},
            {"id": "camp_dead", "when": {"hqLost": 4}, "do": [{"off": "hand"}, {"wait": 3}, {"say": "order"}]},
            {"id": "fin", "when": {"said": "order"}, "do": [{"set": "won"}]}, {"id": "fin2", "when": {"said": "order_gift"}, "do": [{"objective": "camp"}, {"set": "won"}]}, *fallen],
        "dialogs": {
            "fold": fold(), **{f"fell{n}": fell(n) for n in range(4)}, "order": order(False), "order_gift": order(True),
            "walk1": {"lines": [[OSSIAN, "A hundred and four. A hundred and four. Good.", 4], [VAEL, "What are you counting?", 3], [OSSIAN, "Habit.", 3]]},
            "walk2": {"lines": [[OSSIAN, "They step aside for me. Have you noticed? They come at you and at the men, and they step aside for me.", 6], [VAEL, "They are afraid of you.", 3], [OSSIAN, "Yes. That must be it.", 4]]},
            "walk3": {"lines": [[VAEL, "Those are Astartes. Those were Astartes.", 4], [OSSIAN, "They have such a restful look. I had expected them to be angry.", 5]]},
            "hand": {"lines": [[OSSIAN, "They are dying, Captain. Yours and mine. You could end it now. Come here to me, and take my hand. It asks for nothing. It has never asked for anything.", 9]]},
            "taken": {"lines": [[BELLS, "...four. And one.", 4], [OSSIAN, "There. There. That is all it ever was.", 5]]},
            "after": {"lines": [[VAEL, "The gate is shut. The ones who served it are in the east. No prisoners. No speeches.", 6]]}},
        "testPlay": [
            {"id": "t1", "when": {"said": "fold"}, "do": [{"spawn": [[DREAD, -478, 330], [DREAD, -470, 326], [ERAD, -486, 326], [DREAD, -474, 316], [DREAD, -482, 316]], "slot": 1, "group": "tp", "attack": [-440, 110]}, {"wait": 60}, {"spawn": [[DREAD, -470, -40], [DREAD, -480, -44], [ERAD, -490, -40]], "slot": 1, "group": "tq", "attack": [-496, -80]}, {"wait": 30}, {"march": "ossian", "to": [-478, 210]}, {"wait": 20}, {"spawn": [[CHAPLAIN, -398, -298]], "slot": 1, "group": "ossian"}, {"march": "ossian", "to": SEAL4}]},
            {"id": "t5", "when": {"every": 25}, "do": [{"spawn": [[DREAD, -382, -288], [DREAD, -398, -287], [ERAD, -390, -285]], "slot": 1, "group": "tr", "attack": SEAL4}], "on": False},
            {"id": "t6", "when": {"said": "hand"}, "do": [{"on": "t5"}, {"wait": 60}, {"on": "t4"}]},
            {"id": "t4", "when": {"every": 30}, "on": False, "do": [{"spawn": [[DREAD, -150, -390], [DREAD, -140, -396], [ERAD, -146, -380]], "slot": 1, "group": "ts", "attack": CHAOS_HQ}]}],
    }
