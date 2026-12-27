"""Draw moments of a film without the game: same buildings, figures, lights and camera, rendered in Blender.

    tools/filmdraft.sh <spec> <film> <columns> <second> [second ...]     (calls this file inside Blender)

A draft for composing shots and light, not a picture of the game: its map, units, particles and exact fog are missing; the ground is a
plain. Intensities follow the engine's units (candela, lux, EV100), so exposure is close to what the game shows.
"""
import gzip
import json
import math
import os
import struct
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

film_json, film_name, shapes, tex, models, out, *times = sys.argv[sys.argv.index("--") + 1:]
DOC = json.loads(Path(film_json).read_text())
SHAPES = Path(shapes)
INDEX = json.loads((SHAPES / "index.json").read_text())
FILM = DOC["films"]["ig_" + film_name]
W, H, SAMPLES = (int(v) for v in os.environ.get("DRAFT", "640x360x40").split("x"))
MODELS = dict(m.split("=") for m in models.split(",") if m)
B = lambda v: Vector((v[0], v[2], v[1]))  # Unity's left-handed y-up to Blender's z-up


def track(t, keys):
    lin = isinstance(keys, dict)
    keys = keys["lin"] if lin else keys
    i = len(keys) - 1
    while i > 0 and keys[i][0] > t:
        i -= 1
    a = keys[i]
    if t <= a[0] or i == len(keys) - 1:
        return a[1:]
    b = keys[i + 1]
    u = (t - a[0]) / max(1e-4, b[0] - a[0])
    u = u if lin else u * u * (3 - 2 * u)
    return [x + (y - x) * u for x, y in zip(a[1:], b[1:])]


def euler(p, y, r=0.0):
    """Unity's Euler angles as a matrix in Blender's axes"""
    rx, ry, rz = (math.radians(v) for v in (p, y, r))
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    S = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]])
    return Matrix((S @ (Y @ X @ Z) @ S).tolist()).to_4x4()


# ---------------------------------------------------------------- materials
MATS = {}


def material(name):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    image = lambda f, raw=False: _image(n, f, raw)
    if name.startswith("glow:"):
        n.remove(bsdf)
        t = image(f"{tex}/{name[5:]}.png")
        e, tr, add = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeAddShader")
        e.name = "E"
        mul = n.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1; mul.name = "T"
        l.new(t.outputs[0], mul.inputs[1]); l.new(mul.outputs[0], e.inputs[0])
        l.new(e.outputs[0], add.inputs[0]); l.new(tr.outputs[0], add.inputs[1])
        l.new(add.outputs[0], n["Material Output"].inputs[0])
    elif name == "wax":
        bsdf.inputs["Base Color"].default_value = (.8, .7, .5, 1)
    elif name == "ground":
        bsdf.inputs["Base Color"].default_value = (.16, .12, .09, 1); bsdf.inputs["Roughness"].default_value = .9
    else:
        t = image(f"{tex}/{name}_c.png")
        l.new(t.outputs[0], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = {"obsidian": .25, "iron": .5}.get(name, .8)
        if name == "banner":
            l.new(t.outputs[1], bsdf.inputs["Alpha"])
    MATS[name] = m
    return m


def _image(n, f, raw):
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f, check_existing=True)
    if raw:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def mesh(name, v, f, uv, mat, parent):
    m = bpy.data.meshes.new(name)
    m.from_pydata(v[:, [0, 2, 1]].tolist(), [], f.reshape(-1, 3)[:, ::-1].tolist())
    if uv is not None:
        lay = m.uv_layers.new()
        idx = np.empty(len(m.loops), int); m.loops.foreach_get("vertex_index", idx)
        lay.data.foreach_set("uv", uv[idx].ravel())
    m.materials.append(mat)
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


# ---------------------------------------------------------------- figures (.tyrm, skinned with numpy)
class Tyrm:
    cache = {}

    def __new__(cls, name):
        if name not in cls.cache:
            cls.cache[name] = super().__new__(cls)
            cls.cache[name].load(name)
        return cls.cache[name]

    def load(self, name):
        b, self.o = gzip.open(MODELS[name]).read(), 8
        def u32():
            v = struct.unpack_from("<I", b, self.o)[0]; self.o += 4; return v
        def text():
            n = struct.unpack_from("<H", b, self.o)[0]; self.o += 2 + n; return b[self.o - n:self.o].decode()
        def arr(t, n):
            a = np.frombuffer(b, t, n, self.o); self.o += a.nbytes; return a
        self.nj = u32(); self.parent = []
        for _ in range(self.nj):
            text(); self.parent.append(struct.unpack_from("<i", b, self.o)[0]); self.o += 44
        pics = []
        for _ in range(u32()):
            text(); n = u32(); pics.append(b[self.o:self.o + n]); self.o += n
        n = u32()
        self.pos, self.nrm, self.uv = arr("<f4", 3 * n).reshape(-1, 3), arr("<f4", 3 * n), arr("<f4", 2 * n).reshape(-1, 2)
        self.bi, self.bw = arr("<u2", 4 * n).reshape(-1, 4), arr("<f4", 4 * n).reshape(-1, 4)
        self.bind = arr("<f4", 16 * self.nj).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.subs = []
        for _ in range(u32()):
            t = struct.unpack_from("<i", b, self.o)[0]; self.o += 4
            self.subs.append((t, arr("<u4", u32()).astype(int)))
        self.o += 24; self.clips = {}
        for _ in range(u32()):
            c = text(); fps, fr, _loop = struct.unpack_from("<fIB", b, self.o); self.o += 9
            self.clips[c.lower()] = (fps, arr("<f4", fr * self.nj * 10).reshape(fr, self.nj, 10))
        self.mats = []
        for t, _ in self.subs:
            m = bpy.data.materials.new(name); m.use_nodes = True
            p = pics[t]; dds = p[:4] == b"DDS "
            f = Path(tempfile.gettempdir()) / f"draft_{name.replace('/', '_')}_{t}.{'dds' if dds else 'png'}"; f.write_bytes(p)
            node = _image(m.node_tree.nodes, str(f), False)
            if dds:  # stored bottom row first
                mp, uv = m.node_tree.nodes.new("ShaderNodeMapping"), m.node_tree.nodes.new("ShaderNodeUVMap")
                mp.inputs["Scale"].default_value = (1, -1, 1); m.node_tree.links.new(uv.outputs[0], mp.inputs[0]); m.node_tree.links.new(mp.outputs[0], node.inputs[0])
            m.node_tree.links.new(node.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .55
            self.mats.append(m)

    def pose(self, clip, t, loop=True):
        if not clip or clip.lower() not in self.clips:
            return self.pos
        fps, d = self.clips[clip.lower()]
        i = int(max(0, t) * fps); i = i % len(d) if loop else min(i, len(d) - 1)
        w = []
        for j, (px, py, pz, x, y, z, q, sx, sy, sz) in enumerate(d[i]):
            m = np.eye(4)
            m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * q), 2 * (x * z + y * q)], [2 * (x * y + z * q), 1 - 2 * (x * x + z * z), 2 * (y * z - x * q)],
                                  [2 * (x * z - y * q), 2 * (y * z + x * q), 1 - 2 * (x * x + y * y)]]) * [sx, sy, sz]
            m[:3, 3] = px, py, pz
            w.append(w[self.parent[j]] @ m if self.parent[j] >= 0 else m)
        s = np.array(w) @ self.bind
        p = np.c_[self.pos, np.ones(len(self.pos))]
        return np.einsum("nk,nkij,nj->ni", self.bw, s[self.bi], p)[:, :3]


def dyed(m, tint):
    if not tint:
        return m.mats
    out = []
    for x in m.mats:
        x = x.copy(); n = x.node_tree; b = n.nodes["Principled BSDF"].inputs["Base Color"]; src = b.links[0].from_socket
        k = n.nodes.new("ShaderNodeMixRGB"); k.blend_type = "MULTIPLY"; k.inputs[0].default_value = min(1, tint[3]); k.inputs[2].default_value = (*[min(1, c * 2.2) for c in tint[:3]], 1)
        n.links.new(src, k.inputs[1]); n.links.new(k.outputs[0], b); out.append(x)
    return out


rnd = lambda i: (lambda v: v - math.floor(v))(math.sin(i * 127.1 + 311.7) * 43758.547)
ring = lambda r, deg, y=0.0: (math.sin(math.radians(deg)) * r, y, math.cos(math.radians(deg)) * r)


# ---------------------------------------------------------------- one moment
def draw(t, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); Tyrm.cache.clear()
    sc = bpy.context.scene
    vals = {k: v if isinstance(v, list) else [v] for k, v in DOC.get("start", {}).get("hold", {}).items()}
    vals.update({k: track(t, v) for k, v in FILM.get("tracks", {}).items()})
    look = lambda k, d: vals.get("look." + k, [d])
    ev = look("ev", 9.0)[0]
    shock = sum(h[1] * (math.exp(-(t - h[0]) / (h[2] if len(h) > 2 else .6)) if t >= h[0] else 0) for h in FILM.get("hits", []))
    scale = 1 / (1.2 * 2 ** (ev - .3 * shock))
    preset = next((p for x, p in reversed(FILM.get("presets", [])) if x <= t), "Dusk")
    home = None
    base = bpy.data.objects.new("ground", None); sc.collection.objects.link(base)
    for sname in FILM["sets"]:
        s = DOC["sets"][sname]
        at = s["at"]
        if home is None:
            home = at
        root = bpy.data.objects.new(sname, None); sc.collection.objects.link(root)
        root.matrix_world = Matrix.Translation((at[0] - home[0], at[1] - home[1], at[2] if len(at) > 2 else 0)) @ euler(0, s.get("yaw", 0))
        for n, i in enumerate(s["items"], 1):
            iid = f"{sname}.{i.get('id', f'i{n}')}"
            V = lambda k, d=0.0, iid=iid, i=i: (vals.get(f"{iid}.{k}") or [i.get(k, d) if not isinstance(i.get(k), list) else d])[0]
            col = vals.get(f"{iid}.color") or i.get("color") or [1, 1, 1]
            p = i.get("at", [0, 0, 0]); off = [vals.get(f"{iid}.{a}", [0])[0] for a in "xyz"]
            pos = [a + b for a, b in zip(p, off)]
            e = bpy.data.objects.new(iid, None); sc.collection.objects.link(e); e.parent = root
            e.matrix_local = Matrix.Translation(B(pos)) @ euler(i.get("pitch", 0) + vals.get(f"{iid}.pitch", [0])[0], i.get("yaw", 0) + vals.get(f"{iid}.yaw", [0])[0], vals.get(f"{iid}.roll", [0])[0]) @ Matrix.Scale(max(1e-3, i.get("scale", 1) * vals.get(f"{iid}.scale", [1])[0]), 4)
            power = V("power")
            if "shape" in i:
                info = INDEX[iid]; raw = (SHAPES / info["file"]).read_bytes(); o = 0
                for part in info["parts"]:
                    nv, nt = part["v"], part["t"]
                    v = np.frombuffer(raw, "<f4", nv * 3, o).reshape(-1, 3); o += nv * 12
                    uv = np.frombuffer(raw, "<f4", nv * 2, o).reshape(-1, 2); o += nv * 8
                    f = np.frombuffer(raw, "<i4", nt, o); o += nt * 4
                    m = material(part["mat"])
                    if part["mat"].startswith("glow:"):
                        m = m.copy(); g = V("glass"); m.node_tree.nodes["E"].inputs[1].default_value = g * .45; m.node_tree.nodes["T"].inputs[2].default_value = (*col[:3], 1)
                        if g <= .001:
                            continue
                    mesh(part["name"], v, f, uv, m, e)
            elif "model" in i:
                m = Tyrm(i["model"]); clip, ct, sp, loop = i.get("clip"), 0, .9, True
                for c in FILM.get("clips", []):
                    if c[1] == iid and c[0] <= t:
                        clip, ct, sp, loop = c[2], c[0], c[3] if len(c) > 3 else 1, len(c) < 5 or c[4] > 0
                count, seed, loose = int(i.get("count", 1)), i.get("seed", n), i.get("loose", 0); cols = i.get("cols", 6)
                for k in range(count):
                    q, yaw = (0, 0, 0), 0
                    if i.get("ring"):
                        arc = i.get("arc", 360); a = i.get("from", 0) + arc * k / max(1, count if arc >= 360 else count - 1)
                        q = ring(i["ring"] + (rnd(k + seed) - .5) * loose * 2, a); yaw = a + (0 if i.get("out") else 180)
                    elif count > 1:
                        q = ((k % cols - (min(cols, count) - 1) / 2) * i.get("gap", 1.8), 0, -(k // cols) * i.get("gap", 1.8))
                    if loose:
                        q = (q[0] + (rnd(k * 3 + seed) - .5) * loose, 0, q[2] + (rnd(k * 5 + seed) - .5) * loose); yaw += (rnd(k * 7 + seed) - .5) * 40 * min(1, loose)
                    a = bpy.data.objects.new("who", None); sc.collection.objects.link(a); a.parent = e; a.matrix_local = Matrix.Translation(B(q)) @ euler(0, yaw)
                    ph = rnd(k + seed + 200) * 6 if count > 1 else 0
                    v = m.pose(clip, (t - ct) * sp + (ph if loop else -ph * .12 * sp), loop)
                    for (_, f), mat in zip(m.subs, dyed(m, i.get("tint"))):
                        mesh("body", v, f, m.uv, mat, a)
            elif "light" in i and power > .5:
                spot = i["light"] == "spot"
                L = bpy.data.lights.new(iid, "SPOT" if spot else "POINT"); L.energy = 4 * math.pi * power * scale; L.color = col[:3]; L.shadow_soft_size = i.get("radius", .12)
                L.use_shadow = i.get("shadow", 0) > 0
                o = bpy.data.objects.new(iid, L); sc.collection.objects.link(o); o.parent = root; o.location = B(pos)
                if spot:
                    L.spot_size = math.radians(V("angle", 40)); L.spot_blend = .5
                    aim = [a + vals.get(f"{iid}.a{x}", [0])[0] for a, x in zip(i.get("aim", [0, 0, 0]), "xyz")]
                    o.rotation_euler = (B(aim) - B(pos)).to_track_quat("-Z", "Y").to_euler()
            elif "fx" in i:
                size = i.get("size", [2, 3, 2] if i["fx"] == "fire" else [10, 10, 10]); kind = i["fx"]
                def glow(tx, w, h, strength, c, flat=False, up=0.0):
                    m = material("glow:" + tx).copy(); m.node_tree.nodes["E"].inputs[1].default_value = strength; m.node_tree.nodes["T"].inputs[2].default_value = (*c[:3], 1)
                    v = np.array([[-w / 2, 0, -w / 2], [-w / 2, 0, w / 2], [w / 2, 0, w / 2], [w / 2, 0, -w / 2]] if flat else [[-w / 2, up, 0], [w / 2, up, 0], [w / 2, up + h, 0], [-w / 2, up + h, 0]], float)
                    o = mesh(kind, v, np.array([0, 1, 2, 0, 2, 3]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), m, e)
                    if not flat:
                        c2 = o.constraints.new("LOCKED_TRACK"); c2.target = cam_o; c2.track_axis = "TRACK_Y"; c2.lock_axis = "LOCK_Z"
                    return o
                cam_o = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
                if kind == "fire" and power > .02:
                    glow("glow", size[0] * 1.6 * power, size[1] * power, 4, (1, .35, .08))
                elif kind == "rift" and power > .02:
                    for tx, st, c in (("vortex1", 3, (1, .4, .12)), ("vortex2", 3, i.get("color", (1, .2, .05))), ("glow", .7, i.get("color", (1, .2, .05)))):
                        w = size[0] * (3.2 if tx == "glow" else 1.6) * min(1, power); glow(tx, w, w, st * power, c, up=-w / 2)
                elif kind == "disc" and power > .01:
                    glow(i.get("tex", "glow"), size[0], size[0], power * .45, col, flat=True)
                elif kind == "glow" and power > .01:
                    glow(i.get("tex", "glow"), size[0], size[1], power * .45, col, up=-size[1] / 2)
                elif kind == "strike":
                    g = V("age", -1)
                    if 0 <= g < 14:
                        beam = 1 if g < 1.1 else max(0, 1 - (g - 1.1) / .8)
                        if beam:
                            glow("beam", size[0], 400, 5 * beam, col); glow("beam", size[0] * .3, 400, 14 * beam, (1, 1, 1))
                        r = size[0] * 11 * min(1, g / 2.6) ** .5
                        if g < 2.6:
                            glow("ring", r, r, 7 * (1 - g / 2.6) ** 1.8, col, flat=True)
                        glow("smoke", size[0] * 5, size[0] * 5, 1.2 * math.exp(-g / 4), (1, .5, .25))
                elif kind == "smoke" and power > .02:
                    for k in range(5):
                        glow("smoke", size[0], size[1] / 2, .12 * power, i.get("color", (.45, .3, .24)), up=k * size[1] / 6)
    # ground, sun, sky, fog
    g = np.array([[-900, -.02, -900], [-900, -.02, 900], [900, -.02, 900], [900, -.02, -900]], float)
    mesh("plain", g, np.array([0, 1, 2, 0, 2, 3]), None, material("ground"), base)
    sun_lux = vals.get("sun.power", [{"Night": 2.0}.get(preset, 6000.0)])[0]
    if sun_lux > 0:
        S = bpy.data.lights.new("sun", "SUN"); S.energy = sun_lux * scale; S.angle = .01
        k = max(1000.0, min(12000.0, vals.get("sun.temp", [6500 if preset != "Night" else 9500])[0])) / 100
        c = [1 if k <= 66 else 1.29 * (k - 60) ** -.1332, (.39 * math.log(k) - .632) if k <= 66 else 1.13 * (k - 60) ** -.0755, 1 if k >= 66 else 0 if k <= 19 else .543 * math.log(k - 10) - 1.196]
        S.color = [max(0, min(1, x)) ** 2.2 for x in c]
        o = bpy.data.objects.new("sun", S); sc.collection.objects.link(o)
        m = euler(vals.get("sun.high", [35])[0], vals.get("sun.yaw", [322])[0]); o.rotation_euler = (m.to_3x3() @ Vector((0, 1, 0))).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    sky = {"Night": (.010, .016, .035), "Dusk": (.35, .17, .08), "Dawn": (.32, .22, .20), "Morning": (.30, .36, .45)}.get(preset, (.35, .34, .32))
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 2 ** (look("sky", 0.0)[0] - (0 if preset == "Night" else 0) + (9 - ev) * .6) * look("ambient", 1.0)[0]
    mfp = look("fog", 400.0)[0]
    if mfp < 390:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 30)); c = bpy.context.object; c.scale = (700, 700, 62); m = bpy.data.materials.new("fog"); m.use_nodes = True; n = m.node_tree
        n.nodes.remove(n.nodes["Principled BSDF"]); v = n.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Density"].default_value = 1 / mfp; v.inputs["Anisotropy"].default_value = .5; v.inputs["Color"].default_value = (*vals.get("look.fogcolor", [.9, .9, .9]), 1)
        n.links.new(v.outputs[0], n.nodes["Material Output"].inputs["Volume"]); c.data.materials.append(m)
    # camera
    shot = [x for x in FILM["shots"] if x["t"] <= t][-1]; k = FILM["shots"].index(shot)
    end = FILM["shots"][k + 1]["t"] if k + 1 < len(FILM["shots"]) else FILM["length"]
    u = max(0, min(1, (t - shot["t"]) / max(.01, end - shot["t"]))); ea = shot.get("ease", .55); u = u + (u * u * (3 - 2 * u) - u) * ea
    def along(v):
        if not isinstance(v[0], list):
            return v
        f = u * (len(v) - 1); a = min(int(f), len(v) - 2); f -= a
        if len(v) == 2:
            return [x + (y - x) * f for x, y in zip(v[0], v[1])]
        q = [v[max(0, a - 1)], v[a], v[a + 1], v[min(len(v) - 1, a + 2)]]
        return [.5 * (2 * q[1][j] + (q[2][j] - q[0][j]) * f + (2 * q[0][j] - 5 * q[1][j] + 4 * q[2][j] - q[3][j]) * f * f + (3 * q[1][j] - q[0][j] - 3 * q[2][j] + q[3][j]) * f ** 3) for j in range(3)]
    root = bpy.data.objects[shot.get("in", FILM["sets"][0])]; bpy.context.view_layer.update()
    p, l = root.matrix_world @ B(along(shot["p"])), root.matrix_world @ B(along(shot["l"]))
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.location = p; two = lambda x, d: x if x is None else (x if isinstance(x, (int, float)) else x[0] + (x[-1] - x[0]) * u)
    cam.rotation_euler = ((l - p).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(-math.radians(two(shot.get("roll", 0), 0)), 4, "Z")).to_euler()
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(two(shot.get("fov", 40), 40)); cam.data.clip_end = 5000; cam.data.clip_start = .05
    focus = two(shot.get("focus", 0), 0)
    if focus:
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (l - p).length if focus < 0 else focus; cam.data.dof.aperture_fstop = .35
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.volume_bounces = 0; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = math.log2(max(.0005, 1 - vals.get("black", [0])[0])) + vals.get("white", [0])[0]
    if os.environ.get("DEBUG"):
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type == "MESH" and o.parent and o.parent.parent and any(k in (o.parent.name, o.parent.parent.name) for k in os.environ["DEBUG"].split(",")):
                c = [o.matrix_world @ Vector(x) for x in o.bound_box]; print("DEBUG", o.parent.parent.name, [round(min(q[i] for q in c), 1) for i in range(3)], [round(max(q[i] for q in c), 1) for i in range(3)])
        print("DEBUG cam", list(cam.location))
    sc.render.filepath = path; sc.render.image_settings.file_format = "JPEG"; bpy.ops.render.render(write_still=True)


for t in times:
    draw(float(t), f"{out}/{film_name}-{t}.jpg")
