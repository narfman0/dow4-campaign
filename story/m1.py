"""The Last Dawn, mission 1: First Light. An honest war on a city's streets, and the first thing that is wrong."""
from stage import *

VAEL, OSSIAN, MAREK, VOX, BELLS = "speaker_companymaster", "speaker_chaplain", "speaker_guardveteran", "speaker_lieutenant", "speaker_voices"

V1, O1 = [-1.3, .12, 39.0], [1.4, .36, 41.8]     # Vael and Ossian before the altar
VAEL1, OSS1 = (V1, facing(V1, O1)), (O1, facing(O1, V1))
O2, V2 = [0, .5, -6.2], [-3.6, .5, -8.6]         # and beside the stone
OSS2, VAEL2 = (O2, 0), (V2, 40)


SETS = {
    # the north-west square; the nave runs north
    "chapel": {"at": [-427, -54], "yaw": 0, "plot": [-20, 16, -22, 60], "items": cathedral() + [
        figure("vael", "inq/justicar", V1, VAEL1[1], clip="idle_justicar_1", tint=RED),
        figure("ossian", "inq/chaplain", O1, OSS1[1], clip="idle_2_sword")]},
    # the same place from outside, and the ships that came with the morning
    "sky": {"at": [-400, 170, 135], "yaw": 66, "items": fleet(3, 300)},
    # the crypt: a round slab under the nave that nobody carved
    "crypt": {"at": [-259, -44, -60], "yaw": 0, "items": [
        shape("rotunda", id="hall", radius=17.5, height=21, ribs=12, eye=2.6, stone="lime"), *[figure(f"saint{a}", "sob/bld_shrine", ring_at(17.4, a), yaw=a + 180, scale=.8) for a in (0, 60, 120, 240, 300)],
        shape("seal", (0, 0, 0), id="seal", radius=7.5, stone="lime", glass=0, color=HELL),
        *[shape("candles", ring_at(13.6, a + 45), id=f"cc{a}", count=22, radius=.9, seed=a + 1) for a in range(0, 360, 90)],
        *[lamp(f"cl{a}", ring_at(13, a + 45, 1.4), 0, range=18, flicker=1, shadow=512) for a in range(0, 360, 90)],
        shape("rubble", (-9, 0, 7), id="fall", radius=4, count=50, size=1.1, seed=9),
        figure("ossian", "inq/chaplain", O2, 0, clip="idle_2_sword"),
        figure("vael", "inq/justicar", V2, 40, clip="idle_justicar_2", tint=RED),
        spot("down", [2.6, 46, -4], [0, 0, 0], 0, PALE, angle=12, range=90, shadow=2048, vol=5, radius=.05),
        spot("glowup", [0, .7, 0], [0, 12, 0], 0, HELL, angle=110, range=40, vol=.8),
        spot("face", [0, 1.1, -2.6], [0, 2.4, -6.2], 0, HELL, angle=50, range=16, shadow=1024, vol=.2),
        spot("vkey", [-6.5, 4.5, -5.5], [-3.6, 1.8, -8.6], 0, GOLD, angle=34, range=20, shadow=1024, vol=.2),
        spot("rim", [3, 7, -12], [0, 2, -6.4], 0, ICE, angle=40, range=30, vol=.2),
        fog("mist", [0, 5, 0], [44, 12, 44], 20, (.85, .88, 1)),
        fx("motes", "embers", [0, 0, 0], size=[13, 9, 13], count=260, grain=.05, color=HELL, power=0)]},
}


def intro():
    f = Film("chapel", "sky", preset="Morning")
    f.pause(5)
    a = f.say(VAEL, "Orison. Forty million souls and one cathedral. It has not asked the Imperium for anything in six hundred years.")
    b = f.say(VAEL, "Three days ago it asked for us by name.", gap=1)
    c = f.say(OSSIAN, "They built this when the first ships came down, Captain. Before there were streets. They were afraid of the dark, and they built a window.", gap=2)
    d = f.say(VAEL, "The Orks have broken the south wall. We hold half a landing field and the Guard holds less.", gap=1)
    e = f.say(OSSIAN, "And yet the candles are lit. Someone came here this morning, under the guns, and lit them.")
    g = f.say(VAEL, "You sound moved, Chaplain.", gap=1)
    h = f.say(OSSIAN, "I have spent two centuries looking for rot in good men. Allow me one hour in which I find none.")
    i = f.say(VAEL, "You have until the guns are ready.", gap=1)
    j = f.say(OSSIAN, "Captain. The bells. The Guard say they have not been rung since the siege began.", gap=3)
    k = f.say(OSSIAN, "Then why is the rope still moving?", gap=1)
    f.pause(3)
    f.fades(3, 2)
    # over the city: ships in the haze, then the towers, then in through the broken door
    f.shot(0, [[-66, 50, -36], [-46, 37, -22]], [[14, 22, 70], [4, 17, 44]], [50, 44], ease=.6)
    f.shot(a + 5, [[56, 9, -2], [42, 6, 6]], [[-8, 17, 26], [-7, 18, 28]], [48, 42])
    f.shot(b, [[0, 5.0, -10], [0, 4.4, 1.5], [0, 3.4, 9]], [[0, 9, 30], [0, 11, 49], [0, 11, 49]], [46, 42], ease=.8)
    f.shot(c, [[-6.6, 1.0, 33.5], [-5.0, 1.3, 34.5]], [[.6, 1.9, 41], [.4, 2.0, 41]], [34, 30], focus=-1)
    f.shot(c + 8, [[5.5, 14, 6], [2.5, 15.5, 15]], [[-3, 3, 34], [-1, 5, 42]], [50, 46])
    f.face(d, VAEL1, dist=(2.9, 2.4), side=(1.0, .8), fov=30)
    f.shot(e, [[-6.9, .75, 40.4], [-6.6, .85, 42.2]], [[-3.4, 1.1, 43.8], [-1, 1.7, 42.6]], [38, 34], focus=[3.6, 7])
    f.over(g, OSS1, VAEL1, side=.8)
    f.face(h, OSS1, dist=(2.7, 1.9), side=(.9, .5), fov=(28, 25))
    f.shot(i, [[0, 2.1, 8], [0, 2.5, 13]], [[0, 5, 49], [0, 6.5, 49]], [34, 32])
    f.shot(j - 1, [[-1.2, 2.0, 3.6], [-.6, 3.6, 2.6]], [[0, 10.5, 5.2], [0, 10.2, 5.2]], [52, 40], focus=-1)
    f.face(k + 1, OSS1, dist=(2.2, 1.6), side=(-.5, -.3), fov=(26, 22))
    f.hold(look_ev=6.7, look_fog=120, look_fogcolor=[1, .87, .68], look_sky=-1, look_ambient=.3, look_bloom=.32, look_sat=14, look_con=20, sun_yaw=250, sun_high=24, sun_power=5200, sun_temp=4300, sun_vol=1.2)
    f.key("look.ev", (0, 7.6), (b - .01, 7.4), (b, 7.6), (b + 5, 6.7)); f.key("look.fog", (0, 420), (b - .01, 420), (b, 120)); f.key("look.ambient", (0, .9), (b - .01, .9), (b, .3)); f.key("look.sky", (0, 0), (b - .01, 0), (b, -1))
    light_cathedral(f, "chapel", 300000, rose=90000, candles=1.0, glass=.35, key=4000, rim=6000)
    f.key("chapel.bell.swing", (j - 1, 0), (j, 1.2), (k + 2, 6), (k + 6, 9))
    f.key("sky.ship0.z", (0, 0), (a + 6, 36), lin=True); f.key("sky.ship1.z", (0, 0), (a + 6, 30), lin=True)
    return f.done()


def seal():
    f = Film("crypt", preset="Morning")
    f.pause(4)
    a = f.say(VAEL, "This is not on any plan of the city.")
    b = f.say(OSSIAN, "It is older than the plans. The cathedral was not built here to be near Heaven, Captain. It was built here to be a weight.", gap=1)
    c = f.say(VAEL, "On what?", gap=1)
    d = f.say(OSSIAN, "Listen. No, not with the helmet. Do you hear it count?", gap=2)
    e = f.say(BELLS, "...one...", 3, gap=2)
    g = f.say(OSSIAN, "It knows the Orks in the Weavers' Ward. Each of them. It would take them, all in one breath, if we lifted one stone.", gap=1)
    h = f.say(VAEL, "And what does it want for that?")
    i = f.say(OSSIAN, "Nothing. That is what troubles me. It has asked for nothing at all.", gap=1)
    f.pause(2)
    f.fades(3, 2)
    f.shot(0, [[-1, 15.5, 5], [0, 9.5, 12]], [[0, 0, -2], [0, 1, -4]], [58, 50], roll=[-10, 0], ease=.8)
    f.shot(a, [[4.6, 1.9, -13], [3.8, 2.0, -12.6]], [[-1.6, 1.5, -6.5], [-1.4, 1.5, -6.3]], [40, 36], focus=8)
    f.face(b, OSS2, dist=(3.2, 2.5), side=(1.2, .8), up=1.2, fov=(30, 27))
    f.shot(b + 7, [[12, 3.2, 9.5], [8, 4.5, 12.5]], [[0, 2.4, -4], [0, 3.6, -4]], [56, 52])
    f.face(c, VAEL2, dist=(2.6, 2.3), side=.7)
    f.shot(d, [[-4.4, .9, 3.2], [-2.6, .8, 1.0]], [[0, .8, -1.5], [0, 1.6, -5]], [38, 34], focus=[4, 6])
    f.shot(e, [[0, 14, .6], [0, 9.5, .6]], [[0, 0, 0], [0, 0, 0]], [62, 54], roll=[0, 14], ease=.3)
    f.face(g, OSS2, dist=(2.8, 1.9), side=(-.8, -.4), up=1.4, fov=(28, 24))
    f.over(h, VAEL2, OSS2, back=1.9)
    f.shot(i, [[0, .75, 6.5], [0, .8, 4.6]], [[0, 2.0, -6.2], [0, 2.3, -6.2]], [30, 26], focus=-1)
    f.hold(look_reflect=.15, look_ev=6.1, look_fog=70, look_fogcolor=[.85, .88, 1], look_sky=-3, look_ambient=.2, look_vig=.38, look_sat=6, sun_power=0)
    f.key("crypt.down.power", (0, 20000), (e, 16000), (e + .6, 600), (g + 4, 5000))
    for n in range(0, 360, 90):
        f.key(f"crypt.cl{n}.power", (0, 1300), (e - .1, 1300), (e + .4, 120), (g, 900))
        f.key(f"crypt.cc{n}.glass", (0, 9), (e - .1, 9), (e + .4, 1), (g, 7))
    f.key("crypt.seal.glass", (0, .5), (d, 1), (e, 1.6), (e + .4, 14), (e + 2.6, 4), (i, 5), (i + 4, 9))
    f.key("crypt.glowup.power", (0, 0), (e, 100), (e + .4, 7000), (e + 2.6, 700), (i + 4, 2600))
    f.key("crypt.face.power", (0, 0), (d, 300), (e + .4, 2600), (e + 2.6, 900), (g, 1500), (i + 4, 2300))
    f.key("crypt.rim.power", (0, 5200)); f.key("crypt.vkey.power", (0, 2600)); f.key("crypt.motes.power", (0, 0), (e, .1), (e + 1, 1), (i + 4, .7))
    f.key("look.sat", (0, 2), (e, 2), (e + .5, 24), (g + 2, 10))
    f.hit(e + .3, .7, .8)
    return f.done()


def bells(gift):
    """The end of mission 1: the city is saved; the bells ring and nobody stands at the ropes."""
    f = Film("chapel", preset="Dusk", stay=True)
    f.pause(4)
    a = f.say(MAREK, "The Weavers' Ward is clear, my lord. My boys are singing in the street. I never thought I would hear that again.")
    if gift:
        b = f.say(MAREK, "There were nine hundred Orks in the Ward. They just lay down. What do I tell the men that was?", gap=1)
        c = f.say(OSSIAN, "Tell them it was mercy, Colonel. Ours.", gap=1)
    else:
        b = f.say(MAREK, "Six hundred of mine won't sing. But they bought it street by street, and it's ours.", gap=1)
        c = f.say(OSSIAN, "Write their names down, Colonel. All of them. Names are the only thing it cannot take.", gap=1)
    d = f.say(VAEL, "Who rings the bells, Colonel?", gap=5)
    e = f.say(MAREK, "Nobody, my lord. We cut the ropes on the first day. For bandages.", gap=1)
    g = f.say(VAEL, "Ossian.", gap=5)
    h = f.say(VAEL, "Ossian. What do they say?", gap=3)
    i = f.say(OSSIAN, "Nothing, Captain. They are only bells.", gap=4)
    f.pause(4)
    f.fades(3, 3)
    f.shot(0, [[-7, 13.5, 20], [-3, 9, 14]], [[2, 3, 40], [1, 4, 45]], [48, 44], ease=.8)
    f.face(a + 2, VAEL1, dist=(3.4, 2.6), side=(-1.4, -1.0), fov=(30, 28))
    f.over(b, VAEL1, OSS1, back=2.6, side=-.9)
    f.face(c, OSS1, dist=(2.6, 2.0), side=(.9, .6), fov=(28, 25))
    f.shot(d - 4, [[-2.4, 5.2, -1.5], [-1.4, 6.0, 0]], [[0, 10, 5.2], [0, 10, 5.2]], [48, 42], ease=.2)
    f.face(d, VAEL1, dist=(2.4, 2.0), side=(.8, .6), fov=27)
    f.shot(e, [[1.2, 14.5, 9.5], [-.6, 15.5, 8]], [[0, 8, 4.6], [0, 7.5, 4.6]], [54, 50], roll=[8, -6])
    f.shot(g - 4, [[-7.2, .5, 37], [-6.4, .6, 40.5]], [[-3.6, 1.0, 43.8], [-3.6, 1.1, 43.8]], [32, 28], focus=-1)
    f.over(g, VAEL1, OSS1, back=1.5)
    f.shot(h, [[0, 1.2, 22], [0, 2.8, 30]], [[0, 9, 49], [.6, 6, 49]], [40, 36])
    f.face(i - 3, OSS1, dist=(2.8, 1.35), side=(-.5, 0), up=(1.8, 1.9), fov=(26, 22), ease=.3)
    f.hold(look_ev=6.4, look_fog=130, look_fogcolor=[1, .84, .7], look_ambient=.3, look_bloom=.34, sun_yaw=250, sun_high=9, sun_power=4200, sun_temp=2500, sun_vol=1.4)
    f.key("look.ev", (0, 6.4), (g - 4, 6.4), (i, 7.4))
    f.key("look.sat", (0, 12), (g, 8), (i, -20)); f.key("look.sky", (0, -.8), (g, -1.2), (i, -4))
    light_cathedral(f, "chapel", 260000, rose=60000, candles=1, glass=.4, warm=[1, .5, .2])
    for n in range(5):
        f.key(f"chapel.shaft{n}.power", (0, 260000), (g, 170000), (i, 30000))
    # one candle after the other goes out, the altar's last
    for n, c2 in enumerate(("side1", "side2", "side3", "altar2")):
        f.key(f"chapel.{c2}.power", (0, 1000), (g - 3.6 + n * 1.3, 1000), (g - 3.4 + n * 1.3, 0))
        f.key(f"chapel.{('c3', 'c4', 'c5', 'c2')[n]}.glass", (0, 9), (g - 3.6 + n * 1.3, 9), (g - 3.4 + n * 1.3, 0))
    f.key("chapel.altar1.power", (0, 1300), (i, 1300), (i + 3, 700))
    f.key("chapel.key.power", (0, 2600), (g, 2200), (i, 900)); f.key("chapel.rim.power", (0, 6000), (i, 9000)); f.key("chapel.rim.color", (0, PALE), (g, PALE), (i, [1, .3, .16]))
    f.key("chapel.nave.glass", (0, .4), (g, .35), (i, .9)); f.key("chapel.nave.color", (0, [1, 1, 1]), (g, [1, 1, 1]), (i, [1, .3, .2]))
    f.key("chapel.bell.swing", (d - 5, 0), (d - 3, 17), (h, 26), (i + 2, 26), (i + 4, 5)); f.key("chapel.bell2.swing", (d - 3, 0), (d, 21), (h, 30)); f.key("chapel.bell3.swing", (d - 2, 0), (d + 1, 24), (h, 32))
    return f.done()


# ---------------------------------------------------------------- the mission
SM = "unit_spm_"
ORK = "unit_ork_"
INT, ASS, BLADE, OUT, DREAD, ERAD = (SM + u for u in ("intercessor_boltrifle_default", "asintercessor_chainswd_default", "bladeguard_default",
                                                        "outrider_standard_default", "dreadnoughtrdm_onsgatling_default", "eradic_meltarifle_default"))
CAPTAIN, CHAPLAIN = SM + "termcptuniq_default", SM + "chaplainuniq_default"
BOYZ, SHOOTA, NOBZ, DEFF, GRETCH, STORM = (ORK + u for u in ("choppaboy_choppa_default", "shootaboy_shoota_default", "meganob_kustomshoota_default",
                                                            "deffdread_bigshoota_default", "gretchin_blasta_default", "stormboy_choppa_default"))
GUARD, VET, TANK = "unit_imp_guardsman_lasgun_default", "unit_imp_veteran_default", "unit_imp_rogaldorntank_oppressor_default"
ALTAR, STONE, WARD, CAMP = [-420, -50], [-255, -20], [-245, -232], [4, -70]


def mission():
    return {
        "id": "HiveCity_Slums_LastDawn_m1", "canvas": "HiveCity_Slums_c04m02_Beachhead",
        "title": "The Last Dawn I: First Light", "description": "Orison has asked for nothing in six hundred years. Three days ago it asked for you by name.",
        "keepUnits": {"1": False, "2": False, "3": False}, "light": "Morning", "sun": 250, "startsWithCutscene": True, "nudge": 30, "testAt": 200,
        "resources": {"Requisition": 700.0, "Power": 100.0},
        "sets": SETS, "start": {"hold": {"look.fog": 420, "look.fogcolor": [1, .95, .88], "look.sat": 4, "look.evcomp": .6}},
        "cues": {
            # the stone is lifted: one breath of the wrong light over the whole city, then morning again, a little paler
            "breath": {"hold": {"look.sat": -45, "look.tint": [1, .55, .45], "look.evcomp": -.8}, "seconds": 2},
            "after": {"hold": {"look.sat": -8, "look.tint": [1, .95, .93], "look.evcomp": .4}, "seconds": 7},
            "evening": {"light": "Dusk", "hold": {"look.fog": 260, "look.fogcolor": [1, .8, .62], "look.sat": 0}, "seconds": 1}},
        "objectives": [
            {"id": "square", "text": "Fight through to the cathedral square", "start": True, "at": ALTAR, "done": {"flag": "square"}},
            {"id": "ward", "text": "Clear the Weavers' Ward", "start": False, "at": WARD, "done": {"groupDead": "ward"}},
            {"id": "stone", "text": "Or let Ossian lift the stone: bring him to the crypt", "level": "secondary", "start": False, "at": STONE, "done": {"flag": "lifted"}},
            {"id": "camp", "text": "Destroy the Ork headquarters", "start": False, "win": True, "at": CAMP, "done": {"flag": "won"}}],
        "events": [
            {"id": "base", "when": {"at": 0}, "do": [
                {"build": [["bdg_spm_hq_s1", -470, -385], ["bdg_spm_production1_s1", -478, -455]], "slot": 1}, {"ai": False, "slot": 2},
                {"spawn": [[CAPTAIN, -440, -390]], "slot": 1, "group": "vael"}, {"spawn": [[CHAPLAIN, -434, -384]], "slot": 1, "group": "ossian"},
                {"spawn": [[INT, -425, -395], [INT, -415, -388], [ASS, -430, -372]], "slot": 1, "group": "first"},
                {"spawn": [[GUARD, -330, -412], [GUARD, -322, -430], [GUARD, -340, -424], [VET, -345, -408]], "slot": 3, "group": "guard"},
                {"spawn": [[BOYZ, -412, -250], [SHOOTA, -402, -235], [GRETCH, -420, -238]], "slot": 2, "group": "street"},
                {"spawn": [[BOYZ, -400, -110], [SHOOTA, -430, -80], [SHOOTA, -400, -60], [STORM, -450, -40]], "slot": 2, "group": "at_square"},
                {"spawn": [[BOYZ, -250, -240], [BOYZ, -232, -232], [SHOOTA, -255, -222], [SHOOTA, -225, -245], [NOBZ, -240, -222], [NOBZ, -262, -236], [DEFF, -245, -262], [BOYZ, -205, -232], [SHOOTA, -290, -232]],
                 "slot": 2, "group": "ward"},
                {"say": "intro"}]},
            {"id": "begin", "when": {"said": "intro"}, "do": [{"message": "Drive north. The Guard hold the east road", "seconds": 8}, {"wait": 25}, {"on": "raid"}]},
            {"id": "raid", "when": {"every": 95}, "on": False, "do": [{"ping": [-230, -400]}, {"spawn": [[BOYZ, -215, -365], [SHOOTA, -225, -360]], "slot": 2, "group": "raid", "attack": [-335, -418]}]},
            {"id": "help", "when": {"every": 80}, "do": [{"spawn": [[GUARD, -360, -418]], "slot": 3, "group": "guard2", "attack": [-240, -410]}]},
            {"id": "near_square", "when": {"near": ALTAR, "radius": 38}, "do": [{"set": "square"}, {"wait": 2}, {"say": "seal"}]},
            {"id": "choice", "when": {"said": "seal"}, "do": [{"objective": "ward"}, {"objective": "stone"}, {"on": "lift"}, {"say": "offer"}, {"on": "ward_dead"}]},
            {"id": "lift", "when": {"near": STONE, "radius": 14, "by": "ossian"}, "on": False, "do": [
                {"set": "lifted"}, {"campaignFlag": "gift1"}, {"off": "raid"}, {"cue": "breath"}, {"shake": .5, "seconds": 3}, {"say": "taken"}, {"wait": 3}, {"kill": "ward"}, {"wait": 3}, {"cue": "after"}]},
            {"id": "ward_dead", "when": {"groupDead": "ward"}, "on": False, "do": [
                {"off": "lift"}, {"wait": 3}, {"objective": "camp"}, {"ai": True, "slot": 2}, {"give": "Requisition", "amount": 500}, {"give": "Power", "amount": 200},
                {"spawn": [[DREAD, -432, -350], [ERAD, -418, -352]], "slot": 1, "group": "second"}, {"spawn": [[TANK, -300, -420], [VET, -310, -410]], "slot": 3, "group": "armour", "attack": [-95, -250]}, {"say": "ward"}, {"on": "counter"}]},
            {"id": "counter", "when": {"every": 110}, "on": False, "do": [{"ping": [-120, -60]}, {"spawn": [[BOYZ, -115, -80], [STORM, -110, -70], [SHOOTA, -120, -95]], "slot": 2, "group": "waves", "attack": WARD}]},
            {"id": "camp_down", "when": {"hqLost": 2}, "do": [{"off": "counter"}, {"off": "raid"}, {"off": "help"}, {"wait": 3}, {"call": "end_clean"}, {"call": "end_gift"}]},
            {"id": "end_clean", "when": {"called": True}, "if": [{"flag": "lifted", "is": False}], "do": [{"cue": "evening"}, {"say": "bells"}]},
            {"id": "end_gift", "when": {"called": True}, "if": [{"flag": "lifted"}], "do": [{"cue": "evening"}, {"say": "bells_gift"}]},
            {"id": "fin", "when": {"said": "bells"}, "do": [{"set": "won"}]}, {"id": "fin2", "when": {"said": "bells_gift"}, "do": [{"set": "won"}]}],
        "dialogs": {
            "intro": intro(), "seal": seal(), "bells": bells(False), "bells_gift": bells(True),
            "offer": {"lines": [[OSSIAN, "One stone, Captain. Bring me to it, and the Ward is ours without a shot. Or we do it as we always have.", 8], [VAEL, "As we always have, Chaplain. Unless I say otherwise.", 5]]},
            "taken": {"lines": [[BELLS, "...one...", 3], [MAREK, "My lord... the Orks. They have stopped. They are all lying down.", 6], [OSSIAN, "Do not look at them too long, Colonel.", 4]]},
            "ward": {"lines": [[MAREK, "The Ward is ours. Tanks are coming up the east road. Show us the camp and we'll finish it.", 7]]}},
        "testPlay": [
            {"id": "t1", "when": {"said": "intro"}, "do": [{"spawn": [[DREAD, -420, -340], [DREAD, -410, -345], [BLADE, -405, -355], [ERAD, -425, -355], [DREAD, -415, -360]], "slot": 1, "group": "tp", "attack": ALTAR}]},
            {"id": "t2", "when": {"said": "seal"}, "do": [{"wait": 6}, {"spawn": [[DREAD, -400, -225], [DREAD, -390, -235], [DREAD, -385, -222], [BLADE, -395, -240], [ERAD, -405, -235]], "slot": 1, "group": "tq", "attack": WARD}]},
            {"id": "t3", "when": {"said": "ward"}, "do": [{"order": "tq", "attack": CAMP}, {"spawn": [[DREAD, -100, -230], [DREAD, -90, -240], [ERAD, -95, -220], [DREAD, -85, -225], [DREAD, -92, -210]], "slot": 1, "group": "tr", "attack": CAMP}, {"on": "t4"}]},
            {"id": "t4", "when": {"every": 40}, "on": False, "do": [{"spawn": [[DREAD, -100, -200], [ERAD, -95, -205]], "slot": 1, "group": "ts", "attack": CAMP}]}],
    }
