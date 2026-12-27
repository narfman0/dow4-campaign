#!/usr/bin/python3
"""Stone, iron and stained glass for the films, made from numbers:  tools/film_textures.py -> film/assets/tex/*.png
(The glow, rune, smoke and basalt pictures beside them come from the summoning demo's own generator.)"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "film" / "assets" / "tex"
rng = np.random.default_rng(41)


def fbm(n, base, octaves=7, gain=.5, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); amp = 1; tot = 0; f = base
    y, x = np.mgrid[0:n, 0:n] / n
    for _ in range(octaves):
        if f >= n: break
        g = r.random((f, f)); X, Y = x * f, y * f; i, j = X.astype(int), Y.astype(int); u, v = X - i, Y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        a = lambda p, q: g[(j + q) % f, (i + p) % f]
        out += amp * ((a(0, 0) * (1 - u) + a(1, 0) * u) * (1 - v) + (a(0, 1) * (1 - u) + a(1, 1) * u) * v)
        tot += amp; amp *= gain; f *= 2
    return out / tot


def png(name, *ch):
    Image.fromarray((np.clip(np.dstack(ch), 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f"{name}.png")


def surface(name, h, col, smooth, metal, ao, bump):
    """height map -> colour, normal (x in alpha, y in green, as the unit shader reads it), mask (metal, AO, glow, smooth)"""
    n = h.shape[0]; one = np.ones((n, n))
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * bump; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * bump
    l = np.sqrt(dx * dx + dy * dy + 1); nx, ny = -dx / l * .5 + .5, dy / l * .5 + .5
    png(name + "_c", col[..., 0], col[..., 1], col[..., 2], one); png(name + "_n", one, ny, ny, nx)
    png(name + "_m", one * metal if np.isscalar(metal) else metal, ao, one * 0, smooth)


def blocks(n, rows, cols, seed):
    """ashlar: joints as a height map, and one random number per block"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n
    row = (y * rows).astype(int); fx = x * cols + (row % 2) * .5; col = np.floor(fx).astype(int) % cols
    ex = np.minimum(fx % 1, 1 - fx % 1) / cols; ey = np.minimum((y * rows) % 1, 1 - (y * rows) % 1) / rows
    e = np.minimum(ex, ey); return np.clip(e / .006, 0, 1), r.random((rows, cols))[row, col]


def limestone():
    n = 1024; j, b = blocks(n, 8, 4, 3); a, c, d = fbm(n, 6, seed=1), fbm(n, 24, seed=2), fbm(n, 3, seed=5)
    pits = np.clip((c - .62) * 6, 0, 1); h = j * .6 + a * .35 - pits * .35 + b * .08
    tone = .40 + .16 * a + .10 * (b - .5) - .13 * pits; soot = np.clip((d - .5) * 3, 0, 1) * .45
    col = np.dstack([tone * 1.04, tone * .97, tone * .86]) * (1 - soot)[..., None] * (.45 + .55 * j)[..., None]
    surface("lime", h, col, np.clip(.16 + .16 * a - .1 * pits, 0, 1), 0.0, .5 + .5 * j, 5.0)


def iron():
    n = 1024; a, c = fbm(n, 5, seed=11), fbm(n, 40, seed=12); y, x = np.mgrid[0:n, 0:n] / n
    e = np.minimum(np.minimum((x * 4) % 1, 1 - (x * 4) % 1), np.minimum((y * 4) % 1, 1 - (y * 4) % 1)); seam = np.clip(e / .02, 0, 1)
    rx, ry = (x * 32) % 1 - .5, (y * 32) % 1 - .5; near = np.clip((.09 - e) / .02, 0, 1) * np.clip((e - .03) / .01, 0, 1)
    rivet = np.clip(1 - np.hypot(rx, ry) / .3, 0, 1) * near; rust = np.clip((a - .48) * 5, 0, 1)
    h = seam * .5 + rivet * .6 + c * .12 * (1 + rust); base = np.array([.17, .165, .165]); r2 = np.array([.24, .115, .055])
    col = (base * (1 - rust[..., None]) + r2 * rust[..., None]) * (.75 + .5 * c)[..., None] * (.4 + .6 * seam)[..., None]
    surface("iron", h, col, np.clip(.55 - .4 * rust + .1 * c, 0, 1), np.clip(.85 - .8 * rust, 0, 1), .5 + .5 * seam, 5.0)


JEWEL = [(.95, .16, .08), (.98, .55, .10), (.10, .28, .95), (.55, .10, .80), (.10, .62, .45), (.98, .82, .42)]


def glass(im):
    """leaded glass: a soft inner glow and paint noise on every pane; the lead stays black"""
    a = np.asarray(im).astype(float) / 255; n = a.shape[0]
    a = a * (.55 + .75 * fbm(n, 12, seed=21))[..., None]
    g = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(float) / 255
    a = np.clip(a + g * .25, 0, 1); return a


def rose():
    n = 1024; S = 2; N = n * S; im = Image.new("RGB", (N, N)); d = ImageDraw.Draw(im); c = N / 2
    P = lambda r, t: (c + math.cos(t) * r * c, c + math.sin(t) * r * c)
    def pane(r0, r1, t0, t1, col, w):
        pts = [P(r0, t0 + (t1 - t0) * k / 8) for k in range(9)] + [P(r1, t1 - (t1 - t0) * k / 8) for k in range(9)]
        d.polygon(pts, fill=tuple(int(255 * v) for v in col)); d.line(pts + pts[:1], fill=(0, 0, 0), width=w)
    for r0, r1, k, off in ((.13, .30, 12, 0), (.30, .42, 24, .5), (.45, .70, 12, 0), (.45, .70, 12, .5), (.72, .84, 36, 0), (.85, .97, 48, .5)):
        for i in range(k):
            t = (i + off) * 2 * math.pi / k; w = math.pi / k * (.98 if k != 12 or r0 < .4 else .5)
            pane(r0, r1, t - w, t + w, JEWEL[(i * 5 + int(r0 * 10)) % 6 if k > 12 else (i + int(r0 * 10)) % 6], 12)
    for i in range(12):   # petals' round heads
        x, y = P(.70, i * math.pi / 6); r = .085 * c; d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 200, 90), outline=(0, 0, 0), width=14)
    r = .125 * c; d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 225, 150), outline=(0, 0, 0), width=16)
    # the aquila's place in the middle: a plain two-headed bird
    for s in (-1, 1):
        d.polygon([(c, c + .05 * c), (c + s * .10 * c, c - .06 * c), (c + s * .085 * c, c + .01 * c), (c + s * .05 * c, c + .035 * c)], fill=(70, 10, 5))
        d.line([(c, c), (c + s * .025 * c, c - .07 * c)], fill=(70, 10, 5), width=18)
    a = glass(im.resize((n, n), Image.LANCZOS)); y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    png("rose", a[..., 0], a[..., 1], a[..., 2], (np.hypot(x, y) < .975).astype(float))


def lancet():
    n = 1024; im = Image.new("RGB", (n, n)); d = ImageDraw.Draw(im); r = np.random.default_rng(7)
    for i in range(16):
        for k in range(4):
            x0, y0 = k * 256, i * 64; cx, cy = x0 + 128, y0 + 32; col = JEWEL[int(r.integers(6))]; c2 = JEWEL[(i + k) % 6]
            d.rectangle([x0, y0, x0 + 256, y0 + 64], fill=tuple(int(255 * v * .8) for v in col), outline=(0, 0, 0), width=5)
            d.polygon([(cx, y0), (x0 + 256, cy), (cx, y0 + 64), (x0, cy)], fill=tuple(int(255 * v) for v in c2), outline=(0, 0, 0)); d.line([(cx, y0), (x0 + 256, cy), (cx, y0 + 64), (x0, cy), (cx, y0)], fill=(0, 0, 0), width=5)
    for k in range(4):   # a pale saint in every light
        cx = k * 256 + 128
        d.polygon([(cx - 60, 760), (cx - 34, 420), (cx + 34, 420), (cx + 60, 760)], fill=(225, 215, 190), outline=(0, 0, 0)); d.ellipse([cx - 58, 285, cx + 58, 401], fill=(255, 205, 80), outline=(0, 0, 0), width=6)
        d.ellipse([cx - 28, 315, cx + 28, 385], fill=(235, 205, 175), outline=(0, 0, 0), width=5); d.line([(cx, 470), (cx, 740)], fill=(150, 20, 10), width=18)
    a = glass(im); png("lancet", a[..., 0], a[..., 1], a[..., 2], np.ones((n, n)))


def cloth():
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; f = .75 + .25 * np.sin(x * 2 * math.pi * 5 + fbm(n, 3, seed=31) * 5); w = fbm(n, 60, 3, seed=32)
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); d.rectangle([24, 20, n - 25, n - 40], outline=255, width=9)
    for s in (-1, 1):   # wings
        for k in range(5): d.polygon([(256 + s * 14, 200 + k * 16), (256 + s * (190 - k * 26), 150 + k * 26), (256 + s * (170 - k * 26), 172 + k * 26)], fill=255)
        d.line([(256, 230), (256 + s * 30, 165), (256 + s * 52, 172)], fill=255, width=14)
    d.polygon([(236, 190), (276, 190), (268, 300), (256, 330), (244, 300)], fill=255); g = np.asarray(im) / 255.
    tear = (y > .93 - .16 * fbm(n, 9, seed=33)); red = np.dstack([.30 * f, .025 * f, .022 * f]); gold = np.dstack([.62 * f, .43 * f, .15 * f])
    c = (red * (1 - g[..., None]) + gold * g[..., None]) * (.7 + .6 * w)[..., None]; png("banner_c", c[..., 0], c[..., 1], c[..., 2], 1 - tear.astype(float))


for f in (limestone, iron, rose, lancet, cloth):
    f()
print(*sorted(p.name for p in OUT.glob("*")))
