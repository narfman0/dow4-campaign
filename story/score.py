"""The score: which passage of the game's own music plays where in a film.

A cue is (second in the film, piece, second in the piece, length, loudness in dB rms, fade in, fade out), or a function of the film that
returns one, so that a hit of the music can sit on an event of the picture. Loudness: -30 lies under speech, -20 carries a scene.
tools/score_map.py lists passages by mood."""

NEC, DA, L3 = "nec_theme-Main", "spm_theme-Main_DA", "SMTheme Layers L3"
keys = lambda tr: tr["lin"] if isinstance(tr, dict) else tr


def first(f, track):
    """the second a track first changes"""
    k = keys(f["tracks"][track])
    return next(a[0] for a, b in zip(k, k[1:]) if a[1] != b[1])


def hit(n, piece, at, before, after, db, a=3.0, r=3.0):
    """the music's own hit (second `at` of the piece) falls on the n-th blow of the film, in order of time"""
    def cue(f):
        t = sorted(h[0] for h in f["hits"])[n]
        return (t - before, piece, at - before, before + after, db, a, r)
    return cue


def on(track, piece, at, before, after, db, a=3.0, r=3.0):
    def cue(f):
        return (first(f, track) - before, piece, at - before, before + after, db, a, r)
    return cue


BELLS = [(0, L3, 132, 42, -31, 3, 6), on("chapel.c3.glass", "adm_theme-gameplay_Low", 94, 4, 27, -27, 4, 2)]
UNDER = [(0, "nec_theme-gameplay_Low", 40, 46, -32, 3, 6), hit(0, NEC, 91.97, 14, 12, -22, 10, 3)]
VIGIL = [(3, "Nik - Space Marines Gameplay", 84, 44, -33, 4, 8), (50, "adm_theme-gameplay_Low", 90, 48, -32, 6, 3)]


def fell(n):
    """the seal breaks on the theme's great hit; the beast answers with the next"""
    return [(4, "adm_theme-gameplay_Low", 0, 56, -31, 4, 8), hit(0, NEC, 91.97, 9, 24, -21, 7, 6), hit(-1, "nec_theme-Main_vic", 13.9, 11, 14, -19, 4, 3)]


SCORE = {
    "intro": [(0, "spm_theme-Main_def", 0, 36, -25, 1.5, 7), (31, "com_theme-gameplay_Mid_1", 0, 44, -33, 5, 6), on("chapel.bell.swing", "adm_theme-gameplay_Low", 90, 0, 21, -28, 4, 2)],
    "seal": [(0, "adm_theme-gameplay_Low", 0, 36, -31, 3, 1.2), (39, "adm_theme-Main", 0, 30, -29, 4, 3)],
    "bells": BELLS, "bells_gift": BELLS,
    "dig": [(0, "nec_theme-Main_def", 0, 29, -30, 3, 6), (26, "nec_theme-gameplay_Low", 0, 54, -32, 5, 3)],
    "quiet": [(0, "com_theme-gameplay_Low_1", 108, 40, -32, 3, 5), hit(0, "adm_theme-gameplay_Low", 132, 8, 12, -32, 5, 4)],
    "under": UNDER, "under_gift": UNDER,
    "vespers": [(0, "spm_theme-Main_vic", 30, 24, -29, 3, 7), (20, L3, 126, 57, -31, 6, 4)],
    "opens": [(0, "com_theme-gameplay_Mid_2", 0, 37, -33, 3, 1), hit(0, NEC, 13.8, 3, 36, -23, 2.5, 3)],
    "vigil": VIGIL, "vigil_gift": VIGIL,
    "fold": [(13, "com_theme-gameplay_Mid_2", 6, 44, -36, 6, 8), (62, "com_theme-gameplay_High_2", 120, 22, -36, 6, 6), (92, "adm_theme-gameplay_Low", 90, 20, -33, 5, 3)],
    "fell0": fell(0), "fell1": fell(1), "fell2": fell(2), "fell3": fell(3),
    "order": [(2, L3, 126, 38, -32, 4, 7), (44, "spm_theme-Main_DA", 60, 34, -33, 6, 5)],
    "order_gift": [(2, "nec_theme-Main_def", 12, 18, -32, 4, 5), (20, "adm_theme-gameplay_Low", 90, 25, -32, 5, 6), (48, "spm_theme-Main_DA", 60, 34, -33, 6, 5)],
    "back": [(2, L3, 126, 57, -32, 4, 7), (58, "spm_theme-Main_DA", 60, 45, -32, 6, 4)],
    "lance": [(1, "adm_theme-gameplay_Low", 118, 25, -31, 3, .8), hit(0, "nec_theme-Main_vic", 13.9, 0, 21, -22, .005, 5)],
    "ships": [(0, "adm_theme-gameplay_Low", 0, 62, -32, 3, 3)],
    "leaves": [(0, L3, 132, 40, -32, 3, 5), on("pad.lander.y", "spm_theme-Main_DA", 58.5, 1, 14, -23, 1, 2), (71, "spm_theme-Main_vic", 30, 24, -28, 5, 7)],
    "stays": [(0, "nec_theme-Main_def", 6, 24, -32, 3, 6), (24, "Nik - Space Marines Gameplay", 84, 20, -32, 5, 4), on("pad.lander.y", "spm_theme-Main_vic", 12, 1, 14, -23, 1, 3), hit(0, NEC, 91.97, 1, 18, -21, .8, .5)],
    "falls": [(0, "adm_theme-gameplay_Low", 0, 45, -31, 3, 4), on("pad.lander.y", DA, 174, 1, 17, -26, 1, 3), hit(0, NEC, 91.97, 9, 18, -21, 7, .5)],
}
