using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace DoW4Film
{
    /// <summary>
    /// One thing in a set with named values that cues and films can move: "set.item" + ".power", ".color", ".x" ".y" ".z" (added to its
    /// place), ".yaw", ".scale" and what the kind adds. V holds this frame's values, Def the ones from the file.
    /// </summary>
    internal abstract class Item
    {
        internal string Id;
        internal Transform T;
        internal Vector3 Home;
        internal float Yaw, Pitch, Scale = 1f;
        internal readonly Dictionary<string, float[]> Def = new Dictionary<string, float[]>(StringComparer.Ordinal), V = new Dictionary<string, float[]>(StringComparer.Ordinal);
        internal string Clip; internal float ClipAt, ClipSpeed = 1f; internal bool ClipLoop = true;

        internal float F(string k, float d = 0f) => V.TryGetValue(k, out var v) && v.Length > 0 ? v[0] : d;
        internal Color C(string k, Color d) => V.TryGetValue(k, out var v) && v.Length > 2 ? new Color(v[0], v[1], v[2], 1f) : d;

        internal void Place()
        {
            T.localPosition = Home + new Vector3(F("x"), F("y"), F("z"));
            T.localRotation = Quaternion.Euler(Pitch + F("pitch"), Yaw + F("yaw"), F("roll"));
            T.localScale = Vector3.one * (Scale * F("scale", 1f));
        }

        /// <summary>t = a clock that never stops while the game runs, k = the film's own time (or -1).</summary>
        internal abstract void Frame(float t, float k);
        internal virtual void Dark() { }
    }

    /// <summary>A building or prop; "glass" = how bright its windows or runes burn, "swing" = degrees of a bell.</summary>
    internal sealed class Prop : Item
    {
        internal readonly List<Material> Glass = new List<Material>();
        internal Transform Swing;
        internal Color Tint = Color.white;

        internal override void Frame(float t, float k)
        {
            Place();
            var g = F("glass"); var c = C("color", Tint);
            foreach (var m in Glass) Kit.Power(m, c, g);
            if (Swing != null) Swing.localRotation = Quaternion.Euler(F("swing") * Mathf.Sin((k >= 0 ? k : t) * 2.1f), 0, 0);
        }
    }

    /// <summary>One figure or a crowd of them, each with its own place and rhythm.</summary>
    internal sealed class Cast : Item
    {
        internal readonly List<IBody> Who = new List<IBody>();
        internal readonly List<(Vector3 at, float yaw, float phase)> Where = new List<(Vector3, float, float)>();
        internal string Rest; internal float Sway;

        internal override void Frame(float t, float k)
        {
            Place();
            float walk = F("stride");
            for (int i = 0; i < Who.Count; i++)
            {
                var (at, yaw, ph) = Where[i]; var go = Who[i].Go.transform;
                go.localPosition = at + new Vector3(0, Sway * Mathf.Abs(Mathf.Sin(t * 1.7f + ph)), 0);
                go.localRotation = Quaternion.Euler(0, yaw, 0);
                if (Clip != null && k >= ClipAt + ph * .12f)
                    Who[i].Pose(Clip, (k - ClipAt) * ClipSpeed + (ClipLoop ? ph : -ph * .12f * ClipSpeed), ClipLoop);
                else Who[i].Pose(walk > 0 ? Rest : Rest, t * .9f + ph);
            }
        }
    }

    internal sealed class Lamp : Item
    {
        internal const float Gain = 4f; // story numbers are made for the drafts of tools/filmdraft.sh; the game needs this much more
        internal Light L; internal HDAdditionalLightData H; internal Vector3 Aim; internal bool Spot; internal float Flicker; internal int Seed;

        internal override void Frame(float t, float k)
        {
            Place();
            if (Spot)
            {
                var to = Aim + new Vector3(F("ax"), F("ay"), F("az")) - T.localPosition;
                if (to.sqrMagnitude > .01f) T.localRotation = Quaternion.LookRotation(to, Mathf.Abs(to.normalized.y) > .98f ? Vector3.forward : Vector3.up);
                var a = F("angle", 40f); if (Mathf.Abs(L.spotAngle - a) > .1f) { L.spotAngle = a; L.innerSpotAngle = a * .5f; }
            }

            var p = F("power") * Gain * (Flicker > 0 ? Mathf.Lerp(1f, Kit.Flick(t, Seed), Flicker) : 1f);
            bool on = p > .5f; if (L.enabled != on) L.enabled = on;
            if (!on) return;
            L.intensity = p; L.color = C("color", Color.white); H.volumetricDimmer = F("vol", 1f);
        }

        internal override void Dark() { L.enabled = false; }
    }

    internal sealed class Mist : Item
    {
        internal LocalVolumetricFog Fog;

        internal override void Frame(float t, float k)
        {
            Place();
            var d = F("power", 1f); bool on = d > .01f; if (Fog.enabled != on) Fog.enabled = on; if (!on) return;
            var p = Fog.parameters; p.meanFreePath = Mathf.Max(1f, F("mfp", 20f) / d); p.albedo = C("color", Color.white); Fog.parameters = p;
        }

        internal override void Dark() { Fog.enabled = false; }
    }

    /// <summary>Everything made of glowing sprites: fire, embers, dust, smoke, ash, a rift, lightning, a lance from orbit.</summary>
    internal sealed class Fx : Item
    {
        internal string Kind; internal Vector3 Size; internal int Count, Seed; internal float Grain, Speed;
        internal Color Tint; Sprites _a, _b; readonly List<Material> _m = new List<Material>(); readonly List<Transform> _t = new List<Transform>();
        Transform _set;

        internal void Build(Transform set)
        {
            _set = set;
            switch (Kind)
            {
                case "fire":
                    for (int i = 0; i < 2; i++) { var m = Kit.From("Fire_Torch_EAMV"); m.SetFloat("_UseCustomData", 0f); m.SetFloat("_EmissionEV100", 9f); _m.Add(m); _t.Add(Kit.Card("flame", m, Size.x * 1.25f, Size.y, T, .1f)); }
                    _a = new Sprites("embers", 90, Kit.Glow("spark", Color.white, 14f, .2f), set); _b = new Sprites("firesmoke", 40, Kit.Glow("smoke", Color.white, .35f, 2f), set); break;
                case "rift":
                    for (int i = 0; i < 3; i++) { var m = Kit.Glow(i == 1 ? "vortex2" : "vortex1", Tint, 0f); _m.Add(m); var c = Kit.Card("vortex", m, 1.6f, 1.6f, T); c.localPosition = new Vector3(0, 0, i * .02f); _t.Add(c); }
                    { var m = Kit.Glow("glow", Tint, 0f); _m.Add(m); _t.Add(Kit.Card("veil", m, 3.2f, 3.2f, T)); }
                    _a = new Sprites("riftsparks", 900, Kit.Glow("spark", Color.white, 14f, .2f), set); _b = new Sprites("riftbolts", 900, Kit.Glow("beam", Color.white, 7f, .1f), set); break;
                case "strike":
                    _m.Add(Kit.Glow("beam", Tint, 0f, 2f)); _t.Add(Kit.Card("lance", _m[0], 1f, 1f, T, 0f)); _m.Add(Kit.Glow("beam", Color.white, 0f, 2f)); _t.Add(Kit.Card("core", _m[1], 1f, 1f, T, 0f));
                    { var m = Kit.Glow("ring", Tint, 0f, .3f); _m.Add(m); var b = new MB(); b.Quad(new Vector3(-1, 0, -1), new Vector3(-1, 0, 1), new Vector3(1, 0, 1), new Vector3(1, 0, -1), new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }); _t.Add(Kit.Obj("wave", b.Build("wave"), m, T, false).transform); }
                    _a = new Sprites("debris", 500, Kit.Glow("spark", Color.white, 16f, .2f), set); _b = new Sprites("blast", 160, Kit.Glow("smoke", Color.white, 1.2f, 4f), set); break;
                case "glow": case "disc":
                    { var m = Kit.Glow(Entry.Str(Raw, "tex", "glow"), Tint, 0f, .02f); _m.Add(m); if (Kind == "glow") _t.Add(Kit.Card("glow", m, Size.x, Size.y, T)); else { var b = new MB(); float r = Size.x / 2; b.Quad(new Vector3(-r, 0, -r), new Vector3(-r, 0, r), new Vector3(r, 0, r), new Vector3(r, 0, -r), new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }); _t.Add(Kit.Obj("disc", b.Build("disc"), m, T, false).transform); } }
                    break;
                case "bolts": _a = new Sprites("bolts", 900, Kit.Glow("beam", Color.white, 7f, .1f), set); break;
                case "smoke": _a = new Sprites("smoke", Count, Kit.Glow("smoke", Color.white, .5f, 4f), set); break;
                default: _a = new Sprites(Kind, Count, Kit.Glow("spark", Color.white, Kind == "dust" ? 1.2f : 13f, .3f), set); break;
            }
        }

        internal JsonElement Raw;

        internal override void Dark() { _a?.Begin(); _a?.End(); _b?.Begin(); _b?.End(); foreach (var x in _t) x.gameObject.SetActive(false); }

        Vector3 W(Vector3 local) => T.TransformPoint(local);

        internal override void Frame(float t, float k)
        {
            Place();
            float p = F("power"); var c = C("color", Tint); var cam = Director.Eye; if (cam == null) return;
            _a?.Begin(); _b?.Begin();
            foreach (var x in _t) if (x.gameObject.activeSelf != (p > .001f || Kind == "strike")) x.gameObject.SetActive(!x.gameObject.activeSelf);
            switch (Kind)
            {
                case "fire":
                {
                    float a = p * Kit.Flick(t, Seed);
                    for (int i = 0; i < 2; i++) { var d = cam.position - _t[i].position; d.y = 0; if (d.sqrMagnitude > .01f) _t[i].rotation = Quaternion.LookRotation(-d); float s = (1.05f - .2f * i) * a; _t[i].localScale = new Vector3(i == 1 ? -s * .9f : s, s, s); _m[i].SetFloat("_AnimationFrame", Mathf.Repeat(t * 30f + Seed * 11 + i * 27, 64f)); }
                    for (int i = 0; i < 44 && p > .02f; i++) { int id = Seed * 100 + i; float life = 1.3f + 2.2f * Kit.Rnd(id), u = t / life + Kit.Rnd(id + 5000); int gen = (int)u; float q = u - gen, an = Kit.Rnd(id + gen * 31) * 6.28f, w = (.2f + q) * Size.x * .4f; _a.Add(W(new Vector3(Mathf.Cos(an) * w + Kit.Wob(t * .7f + id, 1) * q * 1.4f, Size.y * .3f + q * Size.y * (1f + 1.6f * Kit.Rnd(id + gen + 9)), Mathf.Sin(an) * w)), .035f * Size.x * (1 - q * .7f), new Color(1f, .42f, .12f, 1) * (p * (1 - q) * Mathf.Clamp01(q * 9))); }
                    for (int i = 0; i < 22 && Size.x > 3f && p > .02f; i++) { float u = t * .12f + Kit.Rnd(i + Seed * 7), q = u - (int)u; _b.Add(W(new Vector3(Kit.Wob(t * .1f, i) * Size.x * .5f + q * 6f, Size.y * (.6f + 3f * q), Kit.Wob(t * .1f, i + 40) * Size.x * .4f)), Size.x * (1f + 2.4f * q), new Color(.5f, .16f, .06f, 1) * (p * Mathf.Sin(q * Mathf.PI) * .28f), default, i + t * .1f); }
                    break;
                }
                case "rift":
                {
                    float br = 1 + .06f * Mathf.Sin(t * 5.1f) + .04f * Mathf.Sin(t * 8.7f), open = Mathf.Clamp01(p);
                    for (int i = 0; i < 3; i++) { _t[i].localRotation = Quaternion.Euler(0, 0, (i == 0 ? -62 : i == 1 ? -34 : -96) * t); _t[i].localScale = new Vector3(Size.x, Size.x, 1) * (open * (i == 2 ? .85f : 1f)); }
                    _t[3].localScale = new Vector3(Size.x, Size.x, 1) * open;
                    Kit.Power(_m[0], Color.Lerp(c, new Color(1f, .5f, .15f), .4f), 6.5f * p * br); Kit.Power(_m[1], c, 8f * p); Kit.Power(_m[2], Color.Lerp(c, new Color(.6f, .15f, 1f), .7f), 4.5f * p); Kit.Power(_m[3], c, 2.4f * p * br);
                    for (int i = 0; i < 850 && p > .02f; i++) { float life = 1.6f + 3 * Kit.Rnd(i), u = t / life + Kit.Rnd(i + 40); int gen = (int)u; float q = u - gen, a = Kit.Rnd(i + gen * 91) * 6.28f, r = .72f * Size.x * Mathf.Sqrt(Kit.Rnd(i + gen * 57 + 3)); _a.Add(W(new Vector3(Mathf.Cos(a - q * 1.6f) * r * (1 + q * .7f), Mathf.Sin(a - q * 1.6f) * r - q * q * 3, -q * Size.x * (1.2f + 1.5f * Kit.Rnd(i + 71)))), .012f * Size.x * (1 - q * .6f), Color.Lerp(c, new Color(1f, .5f, .2f, 1), .4f) * (p * (1 - q) * Mathf.Clamp01(q * 12)), T.TransformVector(new Vector3(0, 0, -.03f * Size.x * (1 - q)))); }
                    for (int i = 0; i < 5; i++) { int f = (int)(t * 11) + i * 50; if (Kit.Rnd(f) < .6f || p < .1f) continue; float a = Kit.Rnd(f + 1) * 360; Bolt(_b, W(Quaternion.Euler(0, 0, a) * Vector3.up * .78f * Size.x), W(Quaternion.Euler(0, 0, a + 40 + 80 * Kit.Rnd(f + 2)) * Vector3.up * (.9f + .4f * Kit.Rnd(f + 3)) * Size.x + Vector3.back * Size.x * .4f * Kit.Rnd(f + 4)), f * 17, .022f * Size.x, Color.Lerp(c, Color.white, .3f) * (.8f * open), 4); }
                    break;
                }
                case "strike":
                {
                    // "age" = seconds since the lance came down; below 0 nothing
                    float g = F("age", -1f), on = g < 0 || g > 14 ? 0f : 1f, beam = on * Kit.S(0, .08f, g) * (1 - Kit.S(1.1f, 1.9f, g)), w = Size.x; foreach (var x in _t) x.gameObject.SetActive(on > 0);
                    if (on > 0)
                    {
                        for (int i = 0; i < 2; i++) { var d = cam.position - T.position; d.y = 0; if (d.sqrMagnitude > .01f) _t[i].rotation = Quaternion.LookRotation(-d); _t[i].localScale = new Vector3(w * (i == 0 ? 1f : .3f) * (.4f + .6f * beam) + .001f, 700f, 1); }
                        Kit.Power(_m[0], c, 9f * beam * Kit.Flick(t * 3, Seed)); Kit.Power(_m[1], Color.white, 30f * beam);
                        float wv = Kit.Lin(0, 2.6f, g); _t[2].localPosition = Vector3.up * .8f; _t[2].localScale = Vector3.one * Mathf.Max(.01f, w * 5.5f * Mathf.Pow(wv, .5f)); Kit.Power(_m[2], c, wv >= 1 ? 0 : 16f * Mathf.Pow(1 - wv, 1.8f));
                        for (int i = 0; i < 480; i++) { int id = Seed * 700 + i; float v = 12 + 38 * Kit.Rnd(id), a = Kit.Rnd(id + 1) * 6.28f, el = .5f + Kit.Rnd(id + 2), life = 2f + 3f * Kit.Rnd(id + 3), q = g / life; if (q >= 1) continue; float h = Mathf.Sin(el) * v * g - 11f * g * g; if (h < 0) continue; float r = Mathf.Cos(el) * v * g; _a.Add(W(new Vector3(Mathf.Cos(a) * r, h, Mathf.Sin(a) * r)), .28f * (1 - q), Color.Lerp(c, new Color(1f, .45f, .15f, 1), .6f) * (1 - q), T.TransformVector(new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el) - 22f * g / v, Mathf.Sin(a) * Mathf.Cos(el)) * .9f)); }
                        for (int i = 0; i < 150; i++) { int id = Seed * 300 + i; float life = 5f + 8f * Kit.Rnd(id), q = g / life; if (q >= 1) continue; float a = Kit.Rnd(id + 1) * 6.28f, e = 1 - Mathf.Exp(-g * 1.5f), r = w * (.4f + 2.2f * Kit.Rnd(id + 2)) * e, h = w * (.2f + (i % 3 == 0 ? 4.5f : 1.2f) * Kit.Rnd(id + 3)) * (e + g * .1f); var hot = Color.Lerp(new Color(1f, .55f, .22f, 1), new Color(.30f, .09f, .04f, 1), Kit.S(0, 3.5f, g)); _b.Add(W(new Vector3(Mathf.Cos(a) * r, h, Mathf.Sin(a) * r)), w * (.7f + 1.5f * e), hot * ((1 - q) * Mathf.Clamp01(g * 8) * .55f), default, id + g * .15f); }
                    }

                    break;
                }
                case "glow": _t[0].rotation = Quaternion.LookRotation(_t[0].position - cam.position) * Quaternion.Euler(0, 0, F("spin") * t); Kit.Power(_m[0], c, p); break;
                case "disc": _t[0].localRotation = Quaternion.Euler(0, F("spin") * t, 0); Kit.Power(_m[0], c, p); break;
                case "bolts":
                    for (int i = 0; i < Count; i++) { float u = t * Speed + i * .37f; int n = (int)u; float s = Mathf.Exp(-(u - n) * 3.2f) * p; if (Kit.Rnd(n * 13 + i * 7 + Seed) < .55f || s < .03f) continue; int sd = n * 31 + i * 7 + Seed; var a = new Vector3((Kit.Rnd(sd) - .5f) * Size.x, Size.y, (Kit.Rnd(sd + 1) - .5f) * Size.z); var b = new Vector3((Kit.Rnd(sd + 2) - .5f) * Size.x, 0, (Kit.Rnd(sd + 3) - .5f) * Size.z); Bolt(_a, W(a), W(b), sd + (int)(t * 24) * 101, Grain, c * s, 5); }
                    break;
                case "smoke":
                    for (int i = 0; i < Count && p > .01f; i++) { int id = Seed * 97 + i; float u = t * Speed * (.6f + .8f * Kit.Rnd(id)) + Kit.Rnd(id + 10), q = u - (int)u; var at = new Vector3((Kit.Rnd(id + 20) - .5f) * Size.x + Kit.Wob(t * .05f, id) * Size.x * .2f, q * Size.y, (Kit.Rnd(id + 30) - .5f) * Size.z); _a.Add(W(at), Grain * (.6f + 1.2f * q), c * (Mathf.Sin(q * Mathf.PI) * .35f * p), default, id + t * .08f); }
                    break;
                default: // embers rise, ash falls, dust hangs
                    for (int i = 0; i < Count && p > .01f; i++)
                    {
                        int id = Seed * 97 + i; float u = t * Speed * (.5f + Kit.Rnd(id)) / Mathf.Max(1f, Size.y) + Kit.Rnd(id + 10); int gen = (int)u; float q = u - gen, y = Kind == "ash" ? 1 - q : q;
                        var at = new Vector3((Kit.Rnd(id + gen * 7 + 20) - .5f) * Size.x + Kit.Wob(t * .25f + id, 1) * 2.2f, y * Size.y, (Kit.Rnd(id + gen * 5 + 30) - .5f) * Size.z + Kit.Wob(t * .25f + id, 2) * 2.2f);
                        _a.Add(W(at), Grain * (.5f + Kit.Rnd(id + 40)), c * (p * Mathf.Sin(q * Mathf.PI) * (Kind == "dust" ? .5f : .6f + .4f * Kit.Flick(t * 1.5f, id))));
                    }

                    break;
            }

            _a?.End(); _b?.End();
        }

        static void Bolt(Sprites to, Vector3 a, Vector3 b, int seed, float w, Color c, int depth)
        {
            int n = 1 << depth; var p = new Vector3[n + 1]; p[0] = a; p[n] = b; float amp = (b - a).magnitude * .13f; int s = seed;
            for (int st = n / 2; st > 0; st /= 2) { for (int i = st; i < n; i += st * 2) p[i] = (p[i - st] + p[i + st]) * .5f + new Vector3(Kit.Rnd(++s) - .5f, Kit.Rnd(++s) - .5f, Kit.Rnd(++s) - .5f) * 2 * amp; amp *= .54f; }
            for (int i = 0; i < n; i++) { to.Line(p[i], p[i + 1] + (p[i + 1] - p[i]) * .08f, w, c); to.Line(p[i], p[i + 1], w * 4.5f, c * .12f); if (depth > 4 && Kit.Rnd(++s) > .9f) Bolt(to, p[i], p[i] + (b - a) * (.10f + .14f * Kit.Rnd(++s)) + new Vector3(Kit.Rnd(++s) - .5f, Kit.Rnd(++s) - .5f, Kit.Rnd(++s) - .5f) * 5f, s, w * .5f, c * .55f, 3); }
        }
    }

    /// <summary>A named place on the map with its buildings, figures, lights and effects. Built hidden, shown by cues and films.</summary>
    internal sealed class Set
    {
        internal string Name; internal Transform Root; internal readonly Dictionary<string, Item> Items = new Dictionary<string, Item>(StringComparer.Ordinal); internal bool Shown;
        float[] _plot; readonly List<Renderer> _off = new List<Renderer>();

        /// <summary>"plot": [left, right, back, front] metres: while the set is shown, whatever the map and the battle have standing there is not drawn.</summary>
        void Clear(bool on)
        {
            foreach (var r in _off) if (r != null) r.forceRenderingOff = false; _off.Clear(); if (!on || _plot == null) return;
            float g = Root.position.y; int all = 0;
            foreach (var r in Kit.All<Renderer>())
            {
                if (r == null || !r.enabled || r.forceRenderingOff || r.transform.root.name.StartsWith("film_", StringComparison.Ordinal)) continue; var b = r.bounds; all++;
                if (b.max.y < g + .45f || Mathf.Max(b.size.x, b.size.z) > 150f) continue; // floors and the land itself stay
                var c = Root.InverseTransformPoint(b.center); float ex = b.extents.x * .7f, ez = b.extents.z * .7f;
                if (c.x + ex < _plot[0] || c.x - ex > _plot[1] || c.z + ez < _plot[2] || c.z - ez > _plot[3]) continue;
                r.forceRenderingOff = true; _off.Add(r);
            }

            Entry.Note($"set {Name}: plot cleared of {_off.Count} of {all} things");
        }


        internal static Set Build(string name, JsonElement e)
        {
            var s = new Set { Name = name }; var at = Entry.Vec(e, "at", Vector3.zero); // [x, y of the map] or [x, y, height above the ground]
            float x = at.x, z = at.y, ground = e.TryGetProperty("ground", out var g) ? g.GetSingle() : Kit.GroundAt(x, z);
            s.Root = new GameObject("film_set_" + name).transform; s.Root.position = new Vector3(x, ground + at.z, z); s.Root.rotation = Quaternion.Euler(0, Entry.Num(e, "yaw", 0), 0);
            if (e.TryGetProperty("plot", out var pl)) s._plot = pl.EnumerateArray().Select(x3 => x3.GetSingle()).ToArray();
            int n = 0;
            if (e.TryGetProperty("items", out var items))
                foreach (var i in items.EnumerateArray())
                {
                    n++; var id = Entry.Str(i, "id", "i" + n);
                    try { s.Items[id] = Make(id, i, s.Root, n); }
                    catch (Exception x2) { Entry.Note($"set {name}, item {id}: {x2.Message}"); }
                }

            Entry.Note($"set {name}: {s.Items.Count} of {n} items at {x:0} {z:0}, ground {ground:0.0}");
            s.Show(false);
            return s;
        }

        internal void Show(bool on)
        {
            Shown = on;
            if (!on) foreach (var i in Items.Values) i.Dark();
            if (Root.gameObject.activeSelf != on) Root.gameObject.SetActive(on); Clear(on);
        }

        static Item Make(string id, JsonElement e, Transform root, int n)
        {
            var g = new GameObject("film_" + id).transform; g.SetParent(root, false); Item it;
            var tint = Entry.Col(e, "color", Color.white); int seed = (int)Entry.Num(e, "seed", n);
            if (e.TryGetProperty("shape", out var shape))
            {
                var p = new Prop { Tint = tint }; Shapes.Build(shape.GetString(), g, (k, d) => Entry.Num(e, k, d), (k, d) => Entry.Str(e, k, d));
                foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) if (r.gameObject.name == "film_glass") p.Glass.Add(r.sharedMaterial);
                foreach (var t in g.GetComponentsInChildren<Transform>(true)) if (t.name == "film_swing") p.Swing = t;
                it = p;
            }
            else if (e.TryGetProperty("model", out var model))
            {
                Color? dye = null; if (e.TryGetProperty("tint", out var ti)) dye = new Color(ti[0].GetSingle(), ti[1].GetSingle(), ti[2].GetSingle(), ti[3].GetSingle());
                var who = model.GetString(); bool ours = File.Exists(Path.Combine(Entry.Dir, "assets", "models", who + ".tyrm")); if (!ours && !Stand.Knows(who)) throw new Exception("no model " + who);
                var m = ours ? Kit.Model(who, dye) : null; var c = new Cast { Rest = Entry.Str(e, "clip", null), Sway = Entry.Num(e, "sway", 0) };
                int count = (int)Entry.Num(e, "count", 1); float ring = Entry.Num(e, "ring", 0), arc = Entry.Num(e, "arc", 360), from = Entry.Num(e, "from", 0), gap = Entry.Num(e, "gap", 1.8f), loose = Entry.Num(e, "loose", 0); int cols = (int)Entry.Num(e, "cols", 6);
                for (int i = 0; i < count; i++)
                {
                    Vector3 at = Vector3.zero; float yaw = 0;
                    if (ring > 0) { float a = from + arc * i / Mathf.Max(1, arc >= 360 ? count : count - 1); at = Kit.Ring(ring + (Kit.Rnd(i + seed) - .5f) * loose * 2, a); yaw = a + (Entry.Num(e, "out", 0) > 0 ? 0 : 180); }
                    else if (count > 1) at = new Vector3((i % cols - (Math.Min(cols, count) - 1) / 2f) * gap, 0, -(i / cols) * gap);
                    if (loose > 0) { at += new Vector3(Kit.Rnd(i * 3 + seed) - .5f, 0, Kit.Rnd(i * 5 + seed) - .5f) * loose; yaw += (Kit.Rnd(i * 7 + seed) - .5f) * 40 * Mathf.Min(1, loose); }
                    c.Who.Add(ours ? new Actor(m, g) : new Stand(who, g, Kit.Rnd(i + seed + 200) * 6)); c.Where.Add((at, yaw, count > 1 ? Kit.Rnd(i + seed + 200) * 6 : 0));
                }

                it = c;
            }
            else if (e.TryGetProperty("light", out var light))
            {
                bool spot = light.GetString() == "spot"; var (l, h) = Kit.Light(id, g, spot, Entry.Num(e, "range", 40), Entry.Num(e, "shadow", 0) > 0, 1f, Entry.Num(e, "angle", 40), (int)Mathf.Max(512, Entry.Num(e, "shadow", 0)));
                h.shapeRadius = Entry.Num(e, "radius", .12f); it = new Lamp { L = l, H = h, Spot = spot, Aim = Entry.Vec(e, "aim", Vector3.zero), Flicker = Entry.Num(e, "flicker", 0), Seed = seed };
            }
            else if (e.TryGetProperty("fog", out var size))
            {
                var f = g.gameObject.AddComponent<LocalVolumetricFog>(); var p = f.parameters; p.size = Entry.Vec(size, Vector3.one * 30); p.volumeMask = Entry.Noise(); p.textureTiling = Entry.Vec(e, "tile", new Vector3(4, .8f, 4)); p.textureScrollingSpeed = Entry.Vec(e, "drift", new Vector3(.012f, .004f, -.02f)); p.anisotropy = .35f; p.blendingMode = LocalVolumetricFogBlendingMode.Additive;
                p.positiveFade = new Vector3(.25f, .75f, .25f); p.negativeFade = new Vector3(.25f, .02f, .25f); p.distanceFadeStart = 1000; p.distanceFadeEnd = 1200; p.falloffMode = LocalVolumetricFogFalloffMode.Linear; p.maskMode = LocalVolumetricFogMaskMode.Texture; f.parameters = p; it = new Mist { Fog = f };
            }
            else if (e.TryGetProperty("fx", out var fx))
            {
                var kind = fx.GetString(); var x = new Fx { Kind = kind, Raw = e, Size = Entry.Vec(e, "size", kind == "fire" ? new Vector3(2, 3, 2) : Vector3.one * 10), Count = (int)Entry.Num(e, "count", kind == "bolts" ? 4 : 200), Seed = seed, Grain = Entry.Num(e, "grain", kind == "smoke" ? 9 : kind == "bolts" ? .3f : .07f), Speed = Entry.Num(e, "speed", kind == "smoke" ? .06f : kind == "bolts" ? 1.6f : kind == "dust" ? .4f : 2.5f), Tint = Entry.Has(e, "color") ? tint : kind == "smoke" ? new Color(.45f, .3f, .24f) : new Color(1f, .4f, .12f) };
                x.T = g; x.Build(root); it = x;
            }
            else throw new Exception("needs shape, model, light, fog or fx");

            it.Id = id; it.T = g; it.Home = Entry.Vec(e, "at", Vector3.zero); it.Yaw = Entry.Num(e, "yaw", 0); it.Pitch = Entry.Num(e, "pitch", 0); it.Scale = Entry.Num(e, "scale", 1);
            foreach (var k in new[] { "power", "glass", "swing", "angle", "vol", "mfp", "spin", "age" }) if (Entry.Has(e, k)) it.Def[k] = new[] { Entry.Num(e, k, 0) };
            if (Entry.Has(e, "color")) it.Def["color"] = new[] { tint.r, tint.g, tint.b };
            if (Entry.Num(e, "snap", 0) > 0) { var w = root.TransformPoint(it.Home); it.Home.y += Kit.GroundAt(w.x, w.z, root.position.y) - root.position.y; }
            return it;
        }
    }
}
