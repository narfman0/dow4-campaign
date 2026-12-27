using System;
using System.Collections.Generic;
using UnityEngine;

namespace DoW4Film
{
    /// <summary>
    /// Buildings made from numbers. Every shape adds its parts under one transform; local space is x right, y up, z forward,
    /// the origin on the ground in the middle of its front (nave) or its middle (everything else).
    /// </summary>
    internal static class Shapes
    {
        static float Rnd(int i) => Kit.Rnd(i);

        internal static void Build(string kind, Transform at, Func<string, float, float> num, Func<string, string, string> str)
        {
            var stone = str("stone", kind == "causeway" || kind == "nave" || kind == "tower" || kind == "rubble" || kind == "arch" ? "lime" : kind == "gantry" || kind == "bell" || kind == "ship" ? "iron" : "basalt");
            switch (kind)
            {
                case "nave": Nave(at, stone, (int)num("bays", 6), num("width", 16), num("bay", 7), num("height", 17), num("ruin", .35f)); break;
                case "tower": Tower(at, stone, num("size", 9), num("height", 34), num("ruin", 0)); break;
                case "arch": Arch(at, stone, num("width", 8), num("height", 12), num("depth", 1.6f)); break;
                case "dais": Dais(at, stone, num("radius", 12), (int)num("steps", 3), num("rise", .3f)); break;
                case "hive": Hive(at, stone, num("radius", 60), num("inner", 0), num("arc", 360), (int)num("count", 40), num("height", 60), num("ruin", 0), (int)num("seed", 1)); break;
                case "rotunda": Rotunda(at, stone, num("radius", 18), num("height", 20), (int)num("ribs", 12), num("eye", 3), num("door", 1)); break;
                case "causeway": Causeway(at, stone, num("width", 13), num("length", 90), (int)num("seed", 1)); break;
                case "obelisk": Obelisk(at, stone, num("height", 11)); break;
                case "brazier": Brazier(at, stone); break;
                case "bell": Bell(at, num("size", 2.4f)); break;
                case "rubble": Rubble(at, stone, num("radius", 6), (int)num("count", 40), num("size", 1), (int)num("seed", 1)); break;
                case "gantry": Gantry(at, num("width", 16), num("height", 18), num("depth", 8)); break;
                case "seal": Seal(at, stone, num("radius", 9)); break;
                case "ship": Ship(at, num("length", 150)); break;
                case "pews": Pews(at, (int)num("rows", 6), num("width", 5), num("gap", 2.6f)); break;
                case "banner": Banner(at, num("width", 2.4f), num("height", 6)); break;
                case "candles": Candles(at, (int)num("count", 24), num("radius", 1.4f), (int)num("seed", 1)); break;
                case "pit": Pit(at, stone, num("radius", 22), num("height", 5), (int)num("steps", 3)); break;
                case "barricade": Barricade(at, num("width", 14), (int)num("seed", 1)); break;
                default: throw new Exception("no shape called " + kind);
            }
        }

        static void Put(Transform at, string name, MB m, string stone) { if (!m.Empty) Kit.Obj(name, m.Build(name), Kit.Stone(stone), at); }

        /// <summary>Half the opening's width at a height above the springing line of a pointed arch (two circles).</summary>
        static float Pointed(float half, float rise, float y)
        {
            // circle through (half, 0) and (0, rise) with its centre on the springing line
            float c = (half * half - rise * rise) / (2 * half), r = half - c;
            return Mathf.Max(0f, c + Mathf.Sqrt(Mathf.Max(0f, r * r - y * y)));
        }

        /// <summary>A rib: a pointed arch of square section in the plane z = 0, standing on y = spring.</summary>
        static void Rib(MB m, float half, float spring, float rise, float w, float from = 0f, float to = 1f, int n = 12)
        {
            for (int s = -1; s <= 1; s += 2)
                for (int i = 0; i < n; i++)
                {
                    float a = i / (float)n, b = (i + 1) / (float)n;
                    if (s < 0 ? a < from : a > to) continue;
                    m.Beam(new Vector3(s * Pointed(half, rise, a * rise), spring + a * rise, 0), new Vector3(s * Pointed(half, rise, b * rise), spring + b * rise, 0), w);
                }
        }

        /// <summary>A wall piece in the plane x = 0 between z0 and z1 with a pointed window; the glass goes into its own mesh.</summary>
        static void WindowWall(MB m, MB glass, float z0, float z1, float top, float thick, float sill, float spring, float rise, float half, float cut)
        {
            float mid = (z0 + z1) / 2, t = thick / 2;
            void Strip(float a, float b, float lo, float hi) { hi = Mathf.Min(hi, cut); if (b - a > .01f && hi - lo > .01f) m.Box(new Vector3(-t, lo, a), new Vector3(t, hi, b)); }
            Strip(z0, mid - half, 0, top); Strip(mid + half, z1, 0, top); Strip(mid - half, mid + half, 0, sill);
            const int n = 7;
            for (int i = 0; i < n; i++)
            {
                float y0 = spring + rise * i / n, y1 = spring + rise * (i + 1) / n, w = Pointed(half, rise, rise * (i + .5f) / n);
                Strip(mid - half, mid - w, y0, y1); Strip(mid + w, mid + half, y0, y1);
            }

            Strip(mid - half, mid + half, spring + rise, top);
            if (cut < top) return;
            // tracery: a mullion and a sill moulding
            m.Beam(new Vector3(0, sill, mid), new Vector3(0, spring + rise * .55f, mid), .16f);
            m.Block(new Vector3(0, sill - .12f, mid), new Vector3(thick + .5f, .24f, half * 2 + .4f));
            float gt = spring + rise;
            for (int i = 0; i < 10; i++)
            {
                float y0 = Mathf.Lerp(sill, gt, i / 10f), y1 = Mathf.Lerp(sill, gt, (i + 1) / 10f);
                float w0 = y0 <= spring ? half : Pointed(half, rise, y0 - spring), w1 = y1 <= spring ? half : Pointed(half, rise, y1 - spring);
                Vector2 U(float z, float y) => new Vector2(.0f + .25f * (z - mid + half) / (2 * half), (y - sill) / (gt - sill));
                glass.Quad2(new Vector3(0, y0, mid - w0), new Vector3(0, y0, mid + w0), new Vector3(0, y1, mid + w1), new Vector3(0, y1, mid - w1),
                    new[] { U(mid - w0, y0), U(mid + w0, y0), U(mid + w1, y1), U(mid - w1, y1) });
            }
        }

        static void Column(MB m, float x, float z, float h, float r)
        {
            m.M = Matrix4x4.Translate(new Vector3(x, 0, z));
            m.Lathe(8, r * 1.75f, 0, r * 1.75f, .5f, r * 1.35f, .75f, r * 1.35f, 1f, r, 1.2f, r * .94f, h - 1.1f, r * 1.2f, h - .95f, r * 1.1f, h - .7f, r * 1.7f, h - .15f, r * 1.7f, h);
            for (int k = 0; k < 4; k++) // four shafts around the core
            {
                var c = Kit.Ring(r * 1.05f, k * 90 + 45);
                m.M = Matrix4x4.Translate(new Vector3(x + c.x, 0, z + c.z));
                m.Lathe(6, r * .36f, .9f, r * .34f, h - .9f, r * .5f, h - .6f);
            }

            m.M = Matrix4x4.identity;
        }

        /// <summary>
        /// A cathedral: nave with side aisles' walls, clustered columns, pointed ribs, a gable with a door at z = 0 and an apse with a
        /// rose window at the far end. ruin 0-1: how much of the vault, of one wall and of the front has come down.
        /// </summary>
        static void Nave(Transform at, string stone, int bays, float width, float bay, float height, float ruin)
        {
            float L = bays * bay, hw = width / 2, spring = height * .55f, rise = height * .45f, wall = height * .82f;
            var floor = new MB { Uvs = .18f }; var walls = new MB { Uvs = .16f }; var cols = new MB { Uvs = .22f }; var ribs = new MB { Uvs = .3f }; var glass = new MB(); var vault = new MB { Uvs = .2f };
            floor.Box(new Vector3(-hw - 1.2f, -4f, -2f), new Vector3(hw + 1.2f, .12f, L + 1.5f));
            for (int i = 0; i < 3; i++) floor.Box(new Vector3(-hw * .8f + i * .5f, .1f, L - 7f + i * .7f), new Vector3(hw * .8f - i * .5f, .34f + i * .22f, L + 1f));
            for (int i = 0; i <= bays; i++)
            {
                float z = i * bay;
                for (int s = -1; s <= 1; s += 2)
                {
                    bool broken = Rnd(i * 7 + s * 3 + 11) < ruin * .55f && i > 0 && i < bays;
                    float h = broken ? spring * (.25f + .5f * Rnd(i * 5 + s)) : spring;
                    Column(cols, s * (hw - 1.4f), z, h, .52f);
                    // buttress outside, with a stepped head
                    walls.Box(new Vector3(s * hw - (s < 0 ? 2.2f : -.3f), -4, z - .55f), new Vector3(s * hw + (s < 0 ? -.3f : 2.2f), wall * .62f, z + .55f));
                    walls.Box(new Vector3(s * hw - (s < 0 ? 1.4f : -.3f), wall * .6f, z - .45f), new Vector3(s * hw + (s < 0 ? -.3f : 1.4f), wall * .86f, z + .45f));
                    if (!broken) { ribs.M = Matrix4x4.TRS(new Vector3(s * (hw - .7f), 0, z), Quaternion.identity, Vector3.one); ribs.Beam(new Vector3(0, spring, 0), new Vector3(s * .5f, spring + 1.4f, 0), .4f); ribs.M = Matrix4x4.identity; }
                }

                // transverse ribs; a ruined one stops part of the way
                float from = 0, to = 1;
                if (Rnd(i * 13 + 5) < ruin) { to = .25f + .5f * Rnd(i + 90); }
                if (Rnd(i * 17 + 9) < ruin * .5f) { from = .4f; }
                ribs.M = Matrix4x4.Translate(new Vector3(0, 0, z));
                Rib(ribs, hw - 1.4f, spring, rise, .5f, from, to);
                ribs.M = Matrix4x4.identity;
            }

            for (int i = 0; i < bays; i++)
            {
                float z0 = i * bay, z1 = z0 + bay;
                for (int s = -1; s <= 1; s += 2)
                {
                    float cut = s > 0 && Rnd(i * 3 + 40) < ruin ? wall * (.18f + .5f * Rnd(i + 60)) : wall;
                    var w = new MB { Uvs = .16f, M = Matrix4x4.Translate(new Vector3(s * hw, 0, 0)) };
                    walls.M = w.M; glass.M = w.M;
                    WindowWall(walls, glass, z0, z1, wall, 1.0f, 2.6f, wall * .55f, wall * .27f, bay * .27f, cut);
                    walls.M = glass.M = Matrix4x4.identity;
                }

                // vault: two curved webs per bay, some of them gone so that the light falls in
                for (int s = -1; s <= 1; s += 2)
                    for (int k = 0; k < 6; k++)
                    {
                        if (Rnd(i * 31 + k * 7 + s * 3 + 200) < ruin * 1.15f) continue;
                        float a = k / 6f, b = (k + 1) / 6f; float xa = s * Pointed(hw - 1.4f, rise, a * rise), xb = s * Pointed(hw - 1.4f, rise, b * rise);
                        vault.Quad2(new Vector3(xa, spring + a * rise + .2f, z0), new Vector3(xb, spring + b * rise + .2f, z0), new Vector3(xb, spring + b * rise + .2f, z1), new Vector3(xa, spring + a * rise + .2f, z1));
                    }

                // the longitudinal arches between the columns
                for (int s = -1; s <= 1; s += 2)
                {
                    if (Rnd(i * 7 + s * 3 + 11) < ruin * .55f || Rnd((i + 1) * 7 + s * 3 + 11) < ruin * .55f) continue;
                    ribs.M = Matrix4x4.TRS(new Vector3(s * (hw - 1.4f), 0, (z0 + z1) / 2), Quaternion.Euler(0, 90, 0), Vector3.one);
                    Rib(ribs, bay / 2, spring * .72f, spring * .3f, .34f);
                    ribs.M = Matrix4x4.identity;
                }
            }

            // far end: a wall with a round opening for the rose, and three lancets under it
            float ry = height * .66f, rr = height * .235f, ez = L + .8f;
            const int seg = 28;
            for (int i = 0; i < seg; i++)
            {
                float a0 = i * Mathf.PI * 2 / seg, a1 = (i + 1) * Mathf.PI * 2 / seg; Vector3 P(float a, float r) => new Vector3(Mathf.Cos(a) * r, ry + Mathf.Sin(a) * r, 0);
                Vector3 Edge(float a) // from the ring out to the wall's outline
                {
                    float c = Mathf.Cos(a), s2 = Mathf.Sin(a), t = Mathf.Min(Mathf.Abs(c) > 1e-3f ? hw / Mathf.Abs(c) : 1e9f, s2 > 1e-3f ? (height * 1.02f - ry) / s2 : s2 < -1e-3f ? (ry - height * .4f) / -s2 : 1e9f);
                    return new Vector3(c * t, ry + s2 * t, 0);
                }

                Vector3 f = Vector3.back * .5f, g = Vector3.forward * .5f; var o = new Vector3(0, 0, ez);
                walls.Quad(P(a0, rr) + f + o, Edge(a0) + f + o, Edge(a1) + f + o, P(a1, rr) + f + o); walls.Quad(P(a1, rr) + g + o, Edge(a1) + g + o, Edge(a0) + g + o, P(a0, rr) + g + o);
                walls.Quad(P(a1, rr) + f + o, P(a1, rr) + g + o, P(a0, rr) + g + o, P(a0, rr) + f + o);
                ribs.Beam(P(a0, rr) + f * 1.25f + o, P(a1, rr) + f * 1.25f + o, .34f);
            }

            float ap = hw * 2 / 3;
            for (int k = -1; k <= 1; k++)
            {
                walls.M = glass.M = Matrix4x4.TRS(new Vector3(k * ap, 0, ez), Quaternion.Euler(0, 90, 0), Vector3.one);
                WindowWall(walls, glass, -ap / 2, ap / 2, height * .4f, 1f, 1.6f, height * .24f, height * .12f, ap * .26f, 999);
                walls.M = glass.M = Matrix4x4.identity;
            }

            // front: two piers and a broken gable around the door
            float door = width * .19f;
            for (int s = -1; s <= 1; s += 2)
            {
                float top = height * (s > 0 ? 1 - ruin * .75f : 1f);
                float a = s < 0 ? -hw - .3f : door, b = s < 0 ? -door : hw + .3f;
                walls.Box(new Vector3(a, -4, -1), new Vector3(b, top, 0));
                if (top > height * .9f) for (int k = 0; k < 5; k++) walls.Box(new Vector3(s < 0 ? a + k * 1.1f : a, top + k * 1f, -1), new Vector3(s < 0 ? b : b - k * 1.1f, top + 1 + k * 1f, 0));
                walls.Box(new Vector3(s * (hw + .4f) - 1.1f, -4, -1.8f), new Vector3(s * (hw + .4f) + 1.1f, top * .95f, .6f));
            }

            ribs.M = Matrix4x4.Translate(new Vector3(0, 0, -1.1f)); Rib(ribs, door + .1f, height * .26f, height * .2f, .6f); Rib(ribs, door + .7f, height * .26f, height * .24f, .5f); ribs.M = Matrix4x4.identity;
            Put(at, "floor", floor, stone); Put(at, "walls", walls, stone); Put(at, "columns", cols, stone); Put(at, "ribs", ribs, stone); Put(at, "vault", vault, stone);
            // glass: a dark pane that hides the outside, and the picture that glows (property "glass" of the piece)
            var gm = Kit.Glow("lancet", Color.white, 0f, .01f); var go = Kit.Obj("glass", glass.Build("glass"), gm, at, false); go.name = "film_glass";
            var rm = Kit.Glow("rose", Color.white, 0f, .01f); var rose = Kit.Card("rose", rm, rr * 2.02f, rr * 2.02f, at); rose.localPosition = new Vector3(0, ry, ez); rose.gameObject.name = "film_glass";
        }

        static void Tower(Transform at, string stone, float size, float height, float ruin)
        {
            var m = new MB { Uvs = .16f }; var r = new MB { Uvs = .3f }; float h = size / 2, body = height * .62f;
            for (int s = 0; s < 4; s++)
            {
                m.M = Matrix4x4.Rotate(Quaternion.Euler(0, s * 90, 0)); r.M = m.M;
                float top = ruin > 0 && s < 2 ? body * (1 - ruin * (.4f + .4f * Rnd(s + 70))) : body; float o = size * .2f, sill = body * .52f;
                m.Box(new Vector3(-h, -4, h - 1), new Vector3(h, Mathf.Min(sill, top), h)); if (top <= sill) continue;
                m.Box(new Vector3(-h, sill, h - 1), new Vector3(-o, top, h)); m.Box(new Vector3(o, sill, h - 1), new Vector3(h, top, h)); m.Box(new Vector3(-o, body * .86f, h - 1), new Vector3(o, top, h));
                r.M = m.M * Matrix4x4.Translate(new Vector3(0, 0, h - .3f)); Rib(r, o, body * .7f, body * .15f, .35f); r.M = m.M; r.Block(new Vector3(0, top + .3f, h - .3f), new Vector3(size + .8f, .6f, 1.4f)); r.Block(new Vector3(0, sill - .3f, h), new Vector3(size + .5f, .5f, .8f));
                m.Box(new Vector3(h - .9f, -4, h - .9f), new Vector3(h + .9f, top * .94f, h + .9f));
                if (ruin <= 0) { m.M *= Matrix4x4.Translate(new Vector3(h, top, h)); m.Lathe(4, .9f, 0, .8f, 1.6f, 0f, 5.5f); }
            }

            m.M = r.M = Matrix4x4.identity;
            if (ruin <= 0) { m.M = Matrix4x4.Rotate(Quaternion.Euler(0, 45, 0)); m.Lathe(4, h * 1.3f, body, h * 1.1f, body + 1.2f, .05f, height); m.M = Matrix4x4.identity; }
            Put(at, "tower", m, stone); Put(at, "trim", r, stone);
        }

        /// <summary>A raised road of worn slabs between kerbs, from the origin along +z; its top is the ground of what stands on it.</summary>
        static void Causeway(Transform at, string stone, float W, float L, int seed)
        {
            var m = new MB { Uvs = .2f }; var k = new MB { Uvs = .28f }; float h = W / 2; int n = (int)(L / 2.4f), c = 5;
            m.Box(new Vector3(-h, -7, 0), new Vector3(h, -.12f, L));
            for (int i = 0; i < n; i++) for (int j = 0; j < c; j++)
            {
                int id = seed * 777 + i * 13 + j; float z = i * L / n, x = -h + j * W / c + (i % 2) * .0f, y = -.05f + .06f * Rnd(id); if (Rnd(id + 3) < .04f) continue;
                m.Box(new Vector3(x + .03f, -.6f, z + .03f), new Vector3(x + W / c - .03f, y, z + L / n - .03f));
            }

            for (int s = -1; s <= 1; s += 2) for (int i = 0; i < n; i += 2) { if (Rnd(seed + i * 5 + s) < .12f) continue; float z = i * L / n; k.Box(new Vector3(s > 0 ? h - .1f : -h - .6f, -7, z + .05f), new Vector3(s > 0 ? h + .6f : -h + .1f, .5f + .12f * Rnd(i + s), z + 2 * L / n - .05f)); if (i % 6 == 0) { k.M = Matrix4x4.Translate(new Vector3(s * (h + .25f), .4f, z + .6f)); k.Lathe(8, .55f, 0, .42f, .3f, .34f, 1.4f, .55f, 1.6f, .5f, 1.8f); k.M = Matrix4x4.identity; } }
            Put(at, "causeway", m, stone); Put(at, "kerbs", k, stone);
        }

        /// <summary>A round hall under a ribbed dome with an open eye; niches between the pilasters, a doorway at the back (-z) if "door".</summary>
        static void Rotunda(Transform at, string stone, float R, float H, int ribs, float eye, float door)
        {
            var w = new MB { Uvs = .16f }; var t = new MB { Uvs = .25f }; var f = new MB { Uvs = .18f }; int n = ribs * 4; float sp = H * .5f; Vector3 V(float r, float i, float y) => Kit.Ring(r, i * 360f / n, y);
            for (int i = 0; i < n; i++)
            {
                int k = i % 4; bool niche = k == 1 || k == 2; float r = niche ? R + 1.5f : R; bool gap = door > 0 && Mathf.Abs(i + .5f - n / 2f) < 2f;
                f.Quad(V(0, i, 0), V(R + 2.5f, i, 0), V(R + 2.5f, i + 1, 0), V(0, i + 1, 0)); if (gap) { w.Quad2(V(R, i, sp * .62f), V(R, i + 1, sp * .62f), V(R, i + 1, sp), V(R, i, sp)); w.Quad2(V(R + 9, i, -1), V(R + 9, i + 1, -1), V(R + 9, i + 1, sp), V(R + 9, i, sp)); continue; }
                float top = niche ? sp * .74f : sp; w.Quad2(V(r, i, -1), V(r, i + 1, -1), V(r, i + 1, top), V(r, i, top));
                if (niche) { w.Quad2(V(R, i, top), V(R, i + 1, top), V(R, i + 1, sp), V(R, i, sp)); w.Quad2(V(R, i, top), V(R, i + 1, top), V(r, i + 1, top), V(r, i, top)); if (k == 1) w.Quad2(V(R, i, -1), V(r, i, -1), V(r, i, top), V(R, i, top)); else w.Quad2(V(R, i + 1, -1), V(r, i + 1, -1), V(r, i + 1, top), V(R, i + 1, top)); }
            }

            // the dome in eight rows, every other field sunk in
            const int rows = 8; float Rr(int q) { float a = q / (float)rows * Mathf.PI / 2; return Mathf.Max(eye, R * Mathf.Cos(a)); } float Ry(int q) => sp + (H - sp) * Mathf.Sin(Mathf.Min(1, q / (float)rows) * Mathf.PI / 2);
            for (int q = 0; q < rows; q++) for (int i = 0; i < n; i++)
            {
                float a = Rr(q), b = Rr(q + 1); if (a <= eye + .01f) continue; w.Quad2(V(a, i, Ry(q)), V(a, i + 1, Ry(q)), V(b, i + 1, Ry(q + 1)), V(b, i, Ry(q + 1)));
                if (q % 2 == 1) t.Beam(V(a - .1f, i, Ry(q)), V(a - .1f, i + 1, Ry(q)), .5f);
            }

            for (int s = 0; s < ribs; s++)
            {
                float deg = s * 360f / ribs - 360f / ribs * .125f * 0 - .5f * 360f / n; if (door > 0 && Mathf.Abs(Mathf.DeltaAngle(deg, 180)) < 1.6f * 360f / n) { }
                t.M = Matrix4x4.TRS(Kit.Ring(R - .5f, deg), Quaternion.Euler(0, deg, 0), Vector3.one); t.Box(new Vector3(-.75f, -1, -.6f), new Vector3(.75f, sp - .6f, .6f)); t.Box(new Vector3(-1.05f, -1, -.9f), new Vector3(1.05f, 1.1f, .6f)); t.Box(new Vector3(-1.1f, sp - 1.5f, -1f), new Vector3(1.1f, sp - .5f, .6f)); t.M = Matrix4x4.identity;
                for (int q = 0; q < rows; q++) { float a = Rr(q), b = Rr(q + 1); if (a <= eye + .01f) break; t.Beam(Kit.Ring(a - .3f, deg, Ry(q)), Kit.Ring(b - .3f, deg, Ry(q + 1) + .1f), 1f); }
            }

            for (int i = 0; i < n; i++) { t.Beam(V(R - .5f, i, sp - .2f), V(R - .5f, i + 1, sp - .2f), 1.1f); t.Beam(V(R - .9f, i, sp + .5f), V(R - .9f, i + 1, sp + .5f), .5f); t.Beam(V(eye, i, H - .1f), V(eye, i + 1, H - .1f), 1.1f); }
            Put(at, "rotunda", w, stone); Put(at, "rotundatrim", t, stone); Put(at, "rotundafloor", f, stone);
        }

        /// <summary>A quarter of a hive city: stepped towers with buttresses and spires, bridges between them, lit windows ("glass").
        /// They stand in a ring sector (inner..radius, arc degrees around +z), the highest at its far edge.</summary>
        static void Hive(Transform at, string stone, float radius, float inner, float arc, int count, float height, float ruin, int seed)
        {
            var m = new MB { Uvs = .07f }; var trim = new MB { Uvs = .12f }; var g = new MB(); var dot = new[] { new Vector2(.4f, .4f), new Vector2(.6f, .4f), new Vector2(.6f, .6f), new Vector2(.4f, .6f) };
            var tops = new List<Vector3>();
            for (int i = 0; i < count; i++)
            {
                int id = seed * 1000 + i * 17; float u = (i + .5f) / count, a = (i * 137.508f % arc) - arc / 2, r = Mathf.Lerp(inner, radius, Mathf.Sqrt(u)); var p = Kit.Ring(r, a) + new Vector3(Rnd(id) - .5f, 0, Rnd(id + 1) - .5f) * 6f;
                float H = height * (.35f + .65f * Rnd(id + 2)) * (.6f + .6f * u), w = 5f + 6f * Rnd(id + 3), y = -6f; int tiers = 2 + (int)(3 * Rnd(id + 4)); bool broken = Rnd(id + 5) < ruin; if (broken) H *= .55f;
                var turn = Matrix4x4.TRS(p, Quaternion.Euler(0, a + 20f * (Rnd(id + 6) - .5f), 0), Vector3.one);
                for (int t = 0; t < tiers; t++)
                {
                    float y1 = H * (t + 1) / tiers * (.8f + .2f * (t + 1) / tiers), d = w * (.75f + .4f * Rnd(id + 7 + t)); m.M = trim.M = g.M = turn; m.Box(new Vector3(-w, y, -d), new Vector3(w, y1, d)); trim.Box(new Vector3(-w - .5f, y1 - .7f, -d - .5f), new Vector3(w + .5f, y1 + .3f, d + .5f));
                    int fins = 2 + (int)(w / 2.5f); for (int f = 0; f <= fins; f++) { float x = Mathf.Lerp(-w, w, f / (float)fins); trim.Box(new Vector3(x - .28f, y, -d - .75f), new Vector3(x + .28f, y1 - 1.6f, d + .75f)); }
                    for (int s = -1; s <= 1; s += 2) for (int c = -1; c <= 1; c += 2) { trim.M = turn * Matrix4x4.Translate(new Vector3(s * w, y1 + .3f, c * d)); trim.Lathe(4, .55f, 0, .45f, 1.6f, 0f, 5f + 3f * Rnd(id + t)); }
                    trim.M = turn; int rows = Mathf.Max(1, (int)((y1 - Mathf.Max(y, 0)) / 2.6f)), cols = fins * 2;
                    for (int q = 0; q < rows; q++) for (int c = 0; c < cols; c++) for (int s = -1; s <= 1; s += 2)
                    {
                        if (Rnd(id + q * 31 + c * 7 + s * 3 + t * 101) > .34f) continue; float x = Mathf.Lerp(-w, w, (c + .5f) / cols), h = Mathf.Max(y, 0) + 1.2f + q * 2.6f, z = s * (d + .06f); if (h > y1 - 1.5f) continue;
                        g.Quad2(new Vector3(x - .3f, h - .62f, z), new Vector3(x + .3f, h - .62f, z), new Vector3(x + .3f, h + .62f, z), new Vector3(x - .3f, h + .62f, z), dot);
                        float sx = s * (w + .06f), sz = Mathf.Lerp(-d, d, (c + .5f) / cols); g.Quad2(new Vector3(sx, h - .62f, sz - .3f), new Vector3(sx, h - .62f, sz + .3f), new Vector3(sx, h + .62f, sz + .3f), new Vector3(sx, h + .62f, sz - .3f), dot);
                    }

                    y = y1; w *= .62f + .2f * Rnd(id + 12 + t);
                }

                if (!broken) { m.M = turn * Matrix4x4.Translate(new Vector3(0, y, 0)); m.Lathe(8, w * .9f, 0, w * .7f, H * .06f, w * .22f, H * .14f, w * .16f, H * .22f, 0f, H * .42f); tops.Add(p + Vector3.up * (H * .5f)); }
                else for (int k = 0; k < 4; k++) { m.M = turn; float x = (Rnd(id + 40 + k) - .5f) * 2 * w; m.Box(new Vector3(x - w * .2f, y, -w * .5f), new Vector3(x + w * .2f, y + H * .3f * Rnd(id + 50 + k), w * .5f)); }
            }

            trim.M = Matrix4x4.identity;
            for (int i = 0; i + 1 < tops.Count; i++) for (int j = i + 1; j < tops.Count; j++) { var d = tops[j] - tops[i]; if (d.sqrMagnitude > 900f || Rnd(seed + i * 41 + j) > .3f) continue; var b = new Vector3(tops[j].x, tops[i].y, tops[j].z); trim.Beam(tops[i], b, 1.7f); }
            Put(at, "hive", m, stone); Put(at, "hivetrim", trim, "iron"); if (!g.Empty) Kit.Obj("glass", g.Build("hivelights"), Kit.Glow("glow", Color.white, 0, .1f), at, false).name = "film_glass";
        }

        static void Arch(Transform at, string stone, float width, float height, float depth)
        {
            var m = new MB { Uvs = .2f }; float half = width / 2, sp = height * .5f;
            for (int k = 0; k < 3; k++) { m.M = Matrix4x4.Translate(new Vector3(0, 0, (k - 1) * depth / 3)); Rib(m, half + (k == 1 ? .3f : 0), sp, height * .5f, k == 1 ? 1f : .7f); }
            m.M = Matrix4x4.identity; Column(m, -half, 0, sp, .6f); Column(m, half, 0, sp, .6f); Put(at, "arch", m, stone);
        }

        static void Dais(Transform at, string stone, float radius, int steps, float rise)
        {
            var m = new MB { Uvs = .2f };
            for (int i = 0; i < steps; i++) { float r = radius - i * 1.1f, y = (i + 1) * rise; var a = MB.Poly(32, r, i == 0 ? -5f : y - rise); var b = MB.Poly(32, r, y); m.Loft(a, b); if (i == steps - 1) m.Cap(b); else { var c = MB.Poly(32, r - 1.15f, y); for (int k = 0; k < 32; k++) { int j = (k + 1) % 32; m.Quad(b[j], b[k], c[k], c[j]); } } }
            Put(at, "dais", m, stone);
        }

        static void Obelisk(Transform at, string stone, float H)
        {
            Vector3[] Sq(float w, float y, float b) => new[] { new Vector3(-w + b, y, -w), new Vector3(w - b, y, -w), new Vector3(w, y, -w + b), new Vector3(w, y, w - b), new Vector3(w - b, y, w), new Vector3(-w + b, y, w), new Vector3(-w, y, w - b), new Vector3(-w, y, -w + b) };
            var m = new MB { Uvs = .22f }; Vector3[] a = Sq(1f, .6f, .16f), b2 = Sq(.92f, H * .55f, .17f), c = Sq(.62f, H, .13f), t = Sq(.05f, H + 1.9f, .01f), p0 = Sq(1.5f, -3f, .2f), p1 = Sq(1.5f, .45f, .2f), p2 = Sq(1.25f, .75f, .2f);
            m.Loft(a, b2); m.Loft(b2, c); m.Loft(c, t); m.Loft(p0, p1); m.Loft(p1, p2); m.Cap(p2); Put(at, "obelisk", m, stone);
            // runes on all four sides (property "glass" makes them burn)
            var g = new MB(); float y0 = 1.3f, y1 = H - .5f, w2 = .36f, ym = H * .55f, vm = (ym - y0) / (y1 - y0);
            for (int s = 0; s < 4; s++) { g.M = Matrix4x4.Rotate(Quaternion.Euler(0, s * 90, 0)); g.Quad(new Vector3(w2, y0, 1.02f), new Vector3(-w2, y0, 1.02f), new Vector3(-w2, ym, .95f), new Vector3(w2, ym, .95f), new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, vm), new Vector2(0, vm) }); g.Quad(new Vector3(w2, ym, .95f), new Vector3(-w2, ym, .95f), new Vector3(-w2, y1, .665f), new Vector3(w2, y1, .665f), new[] { new Vector2(0, vm), new Vector2(1, vm), new Vector2(1, 1), new Vector2(0, 1) }); }
            Kit.Obj("glass", g.Build("runes"), Kit.Glow("runecolumn", Color.white, 0, .02f), at, false).name = "film_glass";
        }

        static void Brazier(Transform at, string stone)
        {
            var m = new MB { Uvs = .5f }; m.Lathe(8, .62f, 0, .34f, .35f, .22f, 1.35f, .85f, 1.75f, .95f, 2.05f, .72f, 1.85f);
            var e = MB.Poly(8, .95f, 2.05f);
            foreach (var s in e) { var o = s.normalized; o.y = 0; var t = Vector3.Cross(Vector3.up, o).normalized * .09f; m.Quad2(s - t, s + t, s + o * .25f + Vector3.up * .75f, s + o * .25f + Vector3.up * .75f); }
            Put(at, "brazier", m, stone);
        }

        /// <summary>A bell in a timber frame. The bell hangs in a child "swing" (property "swing" = degrees).</summary>
        static void Bell(Transform at, float s)
        {
            var sw = new GameObject("film_swing").transform; sw.SetParent(at, false); sw.localPosition = new Vector3(0, s * 1.55f, 0);
            var m = new MB { Uvs = .6f }; m.M = Matrix4x4.Translate(new Vector3(0, -s * 1.3f, 0));
            m.Lathe(20, s * .53f, .0f, s * .56f, s * .04f, s * .5f, s * .14f, s * .38f, s * .42f, s * .31f, s * .72f, s * .29f, s * .92f, s * .2f, s * 1.02f, s * .05f, s * 1.06f);
            m.Lathe(20, s * .3f, s * .9f, s * .34f, s * .42f, s * .46f, s * .12f, s * .53f, 0f); m.Block(new Vector3(0, s * 1.15f, 0), new Vector3(s * .16f, s * .24f, s * .16f)); m.Block(new Vector3(0, s * 1.3f, 0), new Vector3(s * 1.5f, s * .16f, s * .2f)); m.M = Matrix4x4.identity; Put(sw, "bell", m, "iron");
            var c = new MB { Uvs = .6f }; c.Beam(new Vector3(0, -.2f * s, 0), new Vector3(0, -1.32f * s, 0), s * .05f); c.Block(new Vector3(0, -1.32f * s, 0), Vector3.one * s * .14f); Put(sw, "clapper", c, "iron");
        }

        static void Rubble(Transform at, string stone, float radius, int count, float size, int seed)
        {
            var m = new MB { Uvs = .3f };
            for (int i = 0; i < count; i++)
            {
                int k = seed * 1000 + i * 11; float r = radius * Mathf.Sqrt(Rnd(k)), s = size * (.25f + 1.1f * Rnd(k + 1) * (1 - r / radius * .6f)); var p = Kit.Ring(r, Rnd(k + 2) * 360, (1 - r / radius) * size * 1.6f * Rnd(k + 3) + s * .15f);
                m.M = Matrix4x4.TRS(p, Quaternion.Euler(Rnd(k + 4) * 70 - 35, Rnd(k + 5) * 360, Rnd(k + 6) * 70 - 35), new Vector3(s * (.7f + .8f * Rnd(k + 7)), s * (.4f + .5f * Rnd(k + 8)), s)); m.Block(Vector3.zero, Vector3.one);
            }

            m.M = Matrix4x4.identity; Put(at, "rubble", m, stone);
        }

        static void Gantry(Transform at, float w, float h, float d)
        {
            var m = new MB { Uvs = .4f }; float x = w / 2, z = d / 2;
            void Mast(float px, float pz) { m.Beam(new Vector3(px, -3, pz), new Vector3(px * .82f, h, pz * .5f), .5f); }
            foreach (var px in new[] { -x, x }) { Mast(px, -z); Mast(px, z); for (int i = 0; i < 6; i++) { float a = i / 6f, b = (i + 1) / 6f; Vector3 P(float t, float sg) => new Vector3(px * Mathf.Lerp(1, .82f, t), h * t, sg * z * Mathf.Lerp(1, .5f, t)); m.Beam(P(a, -1), P(b, 1), .2f); m.Beam(P(a, 1), P(b, -1), .2f); m.Beam(P(b, -1), P(b, 1), .24f); } }
            float q = z * .5f, X = x * .82f; for (int s = -1; s <= 1; s += 2) { m.Beam(new Vector3(-X - 3, h, s * q), new Vector3(X + 7, h, s * q), .5f); m.Beam(new Vector3(-X - 3, h + 2, s * q), new Vector3(X + 7, h + 2, s * q), .3f); for (int i = 0; i < 12; i++) { float a = Mathf.Lerp(-X - 3, X + 7, i / 12f), b = Mathf.Lerp(-X - 3, X + 7, (i + 1) / 12f); m.Beam(new Vector3(a, h + (i % 2) * 2, s * q), new Vector3(b, h + ((i + 1) % 2) * 2, s * q), .18f); } }
            m.Block(new Vector3(0, h - .5f, 0), new Vector3(3, 1.6f, d * .7f)); for (int k = 0; k < 4; k++) { float cx = k < 2 ? -1 : 1, cz = k % 2 == 0 ? -1 : 1; m.Beam(new Vector3(cx * .8f, h - 1, cz * .8f), new Vector3(cx * 2.4f, h * .34f, cz * 2.4f), .1f); }
            m.Block(new Vector3(0, h * .32f, 0), new Vector3(5.6f, .5f, 5.6f)); Put(at, "gantry", m, "iron");
        }

        /// <summary>A great round slab in a broken ring of kerb stones; its runes are the "glass".</summary>
        static void Seal(Transform at, string stone, float r)
        {
            var m = new MB { Uvs = .2f }; var a = MB.Poly(48, r, -4); var b = MB.Poly(48, r, .35f); var c = MB.Poly(48, r - .5f, .5f); m.Loft(a, b); m.Loft(b, c); m.Cap(c); Put(at, "slab", m, "obsidian");
            m = new MB { Uvs = .3f }; int n = 24; for (int i = 0; i < n; i++) { if (Rnd(i + 500) < .2f) continue; float h = .55f + .55f * Rnd(i + 510); m.M = Matrix4x4.TRS(Kit.Ring(r + 1.1f, i * 360f / n), Quaternion.Euler(Rnd(i + 520) * 8 - 4, i * 360f / n, Rnd(i + 530) * 8 - 4), Vector3.one); m.Box(new Vector3(-r * .11f, -3, -.7f), new Vector3(r * .11f, h, .7f)); }
            m.M = Matrix4x4.identity; Put(at, "kerb", m, stone); var g = new MB(); float R = r - .8f; g.Quad(new Vector3(-R, .56f, -R), new Vector3(-R, .56f, R), new Vector3(R, .56f, R), new Vector3(R, .56f, -R), new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }); Kit.Obj("glass", g.Build("sealrunes"), Kit.Glow("runecircle_rgb", Color.white, 0, .02f), at, false).name = "film_glass";
        }

        /// <summary>An Imperial cruiser: a long gothic hull with a ram prow, spires on its back and lit gun decks ("glass").</summary>
        static void Ship(Transform at, float L)
        {
            var m = new MB { Uvs = .05f }; float w = L * .07f, h = L * .06f; Vector3[] Sec(float z, float sw, float sh, float y = 0) => new[] { new Vector3(-w * sw, y - h * sh, z), new Vector3(-w * sw * 1.15f, y, z), new Vector3(-w * sw * .7f, y + h * sh, z), new Vector3(w * sw * .7f, y + h * sh, z), new Vector3(w * sw * 1.15f, y, z), new Vector3(w * sw, y - h * sh, z) };
            var s = new[] { Sec(-L * .5f, .8f, .8f), Sec(-L * .44f, 1.15f, 1.15f), Sec(-L * .2f, 1.1f, 1.05f), Sec(L * .2f, .85f, .8f), Sec(L * .3f, .8f, .8f), Sec(L * .31f, 1.15f, 1.2f), Sec(L * .42f, .8f, 1f, -h * .1f), Sec(L * .5f, .06f, .5f, -h * .3f) };
            for (int i = 0; i + 1 < s.Length; i++) for (int k = 0; k < 6; k++) { int j = (k + 1) % 6; m.Quad2(s[i][k], s[i][j], s[i + 1][j], s[i + 1][k]); }
            for (int k = 1; k < 5; k++) m.Quad2(s[0][0], s[0][k], s[0][k + 1], s[0][0]);
            for (int i = 0; i < 26; i++) { float z = Mathf.Lerp(-L * .46f, L * .24f, i / 25f), t = h * (.5f + 1.7f * Rnd(i + 5) * Mathf.Lerp(1.6f, .4f, i / 25f)), x = (Rnd(i + 30) - .5f) * w; m.M = Matrix4x4.Translate(new Vector3(x, h * .8f, z)); m.Lathe(4, L * .012f, 0, L * .011f, t * .6f, 0, t); }
            m.M = Matrix4x4.identity; for (int i = 0; i < 18; i++) for (int sd = -1; sd <= 1; sd += 2) { float z = Mathf.Lerp(-L * .4f, L * .18f, i / 17f); m.Block(new Vector3(sd * w * 1.2f, 0, z), new Vector3(w * .3f, h * .5f, L * .016f)); }
            Put(at, "hull", m, "iron");
            var g = new MB(); var dot = new[] { new Vector2(.4f, .4f), new Vector2(.6f, .4f), new Vector2(.6f, .6f), new Vector2(.4f, .6f) }; for (int i = 0; i < 90; i++) for (int sd = -1; sd <= 1; sd += 2) { float z = Mathf.Lerp(-L * .42f, L * .26f, Rnd(i + 200)), y = Mathf.Lerp(-h * .7f, h * .6f, Rnd(i * 3 + 300)), x = sd * w * 1.42f, q = L * .002f; g.Quad2(new Vector3(x, y - q, z - q), new Vector3(x, y - q, z + q), new Vector3(x, y + q, z + q), new Vector3(x, y + q, z - q), dot); }
            for (int k = 0; k < 3; k++) { float r = h * .5f; var c = new Vector3((k - 1) * w * .7f, 0, -L * .505f); g.Quad2(c + new Vector3(-r, -r, 0), c + new Vector3(r, -r, 0), c + new Vector3(r, r, 0), c + new Vector3(-r, r, 0), new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }); }
            Kit.Obj("glass", g.Build("shiplights"), Kit.Glow("glow", Color.white, 0, .1f), at, false).name = "film_glass";
        }

        static void Pews(Transform at, int rows, float w, float gap)
        {
            var m = new MB { Uvs = .5f };
            for (int i = 0; i < rows; i++) for (int s = -1; s <= 1; s += 2)
            {
                int k = i * 9 + s; bool down = Rnd(k + 800) < .22f; m.M = Matrix4x4.TRS(new Vector3(s * (w / 2 + 1.5f) + Rnd(k + 810) * .3f, .12f, i * gap), Quaternion.Euler(down ? -70 : 0, (Rnd(k + 820) - .5f) * (down ? 40 : 5), 0), Vector3.one);
                m.Box(new Vector3(-w / 2, .55f, -.35f), new Vector3(w / 2, .68f, .35f)); m.Box(new Vector3(-w / 2, .55f, -.45f), new Vector3(w / 2, 1.45f, -.33f)); foreach (var x in new[] { -w / 2, w / 2 }) m.Box(new Vector3(x - .08f, 0, -.5f), new Vector3(x + .08f, 1.65f, .4f));
            }

            m.M = Matrix4x4.identity; Put(at, "pews", m, "basalt");
        }

        static void Banner(Transform at, float w, float h)
        {
            var m = new MB(); int n = 10; float Z(float x, float y) => .18f * Mathf.Sin(x * 6.5f) * (1 - y * .6f);
            for (int i = 0; i < n; i++) for (int k = 0; k < 6; k++) { float a = i / (float)n, b = (i + 1) / (float)n, c = k / 6f, d = (k + 1) / 6f; Vector3 P(float u, float v) => new Vector3((u - .5f) * w, -h * (1 - v), Z(u, v)); m.Quad2(P(a, c), P(b, c), P(b, d), P(a, d), new[] { new Vector2(a, c), new Vector2(b, c), new Vector2(b, d), new Vector2(a, d) }); }
            Kit.Obj("banner", m.Build("banner"), Kit.Lit(Color.white, .15f, 0, "banner_c", true), at); var r = new MB { Uvs = .6f }; r.Beam(new Vector3(-w * .58f, .05f, 0), new Vector3(w * .58f, .05f, 0), .14f); Put(at, "rod", r, "iron");
        }

        static void Candles(Transform at, int count, float radius, int seed)
        {
            var g = new MB(); var all = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }; var m = new MB(); for (int i = 0; i < count; i++) { int k = seed * 100 + i * 5; float h = .15f + .5f * Rnd(k + 2), r = .05f + .04f * Rnd(k + 3); m.M = Matrix4x4.Translate(Kit.Ring(radius * Mathf.Sqrt(Rnd(k)), Rnd(k + 1) * 360)); m.Lathe(7, r * 1.5f, 0, r, .05f, r, h, r * .5f, h + .02f); g.M = m.M; float f = .07f + .03f * Rnd(k + 4); g.Quad2(new Vector3(-f, h - .03f, 0), new Vector3(f, h - .03f, 0), new Vector3(f, h + f * 3.4f, 0), new Vector3(-f, h + f * 3.4f, 0), all); g.Quad2(new Vector3(0, h - .03f, -f), new Vector3(0, h - .03f, f), new Vector3(0, h + f * 3.4f, f), new Vector3(0, h + f * 3.4f, -f), all); }
            m.M = Matrix4x4.identity; Kit.Obj("candles", m.Build("candles"), Kit.Lit(new Color(.85f, .76f, .58f), .55f, 0), at);
            Kit.Obj("glass", g.Build("flames"), Kit.Glow("glow", Color.white, 0, .02f), at, false).name = "film_glass";
        }

        /// <summary>The rim of an excavation: terraces that climb outwards, with gaps to look and walk through.</summary>
        static void Pit(Transform at, string stone, float radius, float height, int steps)
        {
            var m = new MB { Uvs = .15f }; int n = 40;
            for (int s = 0; s < steps; s++) for (int i = 0; i < n; i++)
            {
                if (i % 10 < 2) continue; float a0 = i * 360f / n, a1 = (i + 1) * 360f / n, r = radius + s * 3.2f, y = height * (s + .75f + .35f * Rnd(i * 3 + s)) / steps; Vector3 V(float a, float rr, float yy) => Kit.Ring(rr, a, yy);
                m.Quad2(V(a0, r, -3), V(a1, r, -3), V(a1, r + .5f, y), V(a0, r + .5f, y)); m.Quad2(V(a0, r + .5f, y), V(a1, r + .5f, y), V(a1, r + 3.8f, y), V(a0, r + 3.8f, y)); m.Quad2(V(a0, r + 3.8f, y), V(a1, r + 3.8f, y), V(a1, r + 5, -3), V(a0, r + 5, -3)); m.Quad2(V(a0, r, -3), V(a0, r + .5f, y), V(a0, r + 3.8f, y), V(a0, r + 5, -3)); m.Quad2(V(a1, r, -3), V(a1, r + .5f, y), V(a1, r + 3.8f, y), V(a1, r + 5, -3));
            }

            Put(at, "pit", m, stone);
        }

        static void Barricade(Transform at, float w, int seed)
        {
            var m = new MB { Uvs = .4f }; int n = Mathf.Max(3, (int)(w / 1.7f));
            for (int i = 0; i < n; i++) { int k = seed * 90 + i * 7; float x = (i + .5f) / n * w - w / 2; m.M = Matrix4x4.TRS(new Vector3(x, .75f, (Rnd(k) - .5f) * .6f), Quaternion.Euler(-14 + Rnd(k + 1) * 10, (Rnd(k + 2) - .5f) * 22, (Rnd(k + 3) - .5f) * 14), Vector3.one); m.Block(Vector3.zero, new Vector3(1.75f, 1.7f + .5f * Rnd(k + 4), .22f)); m.Beam(new Vector3(0, .4f, .1f), new Vector3(0, -.8f, 1.4f), .16f); }
            m.M = Matrix4x4.identity; Put(at, "barricade", m, "iron");
        }
    }
}
