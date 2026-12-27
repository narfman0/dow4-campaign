using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace DoW4Film
{
    /// <summary>Camera-facing sprites in one mesh, rewritten every frame.</summary>
    internal sealed class Sprites
    {
        readonly Vector3[] _v;
        readonly Color[] _c;
        readonly Mesh _m;
        readonly int _max;
        readonly GameObject _go;
        int _n, _last;

        public Sprites(string name, int max, Material mat, Transform root)
        {
            _max = max;
            _v = new Vector3[max * 4]; _c = new Color[max * 4];
            var u = new Vector2[max * 4]; var ix = new int[max * 6]; var nn = new Vector3[max * 4];
            for (int i = 0; i < max; i++)
            {
                int k = 6 * i, b = 4 * i;
                u[b] = new Vector2(0, 0); u[b + 1] = new Vector2(1, 0); u[b + 2] = new Vector2(1, 1); u[b + 3] = new Vector2(0, 1);
                ix[k] = b; ix[k + 1] = b + 2; ix[k + 2] = b + 1; ix[k + 3] = b; ix[k + 4] = b + 3; ix[k + 5] = b + 2;
            }

            for (int i = 0; i < nn.Length; i++) nn[i] = Vector3.up;
            _m = new Mesh { name = "film_" + name, indexFormat = IndexFormat.UInt32, hideFlags = HideFlags.DontUnloadUnusedAsset };
            _m.MarkDynamic(); _m.vertices = _v; _m.normals = nn; _m.uv = u; _m.colors = _c; _m.SetTriangles(ix, 0);
            _m.bounds = new Bounds(Vector3.zero, Vector3.one * 6000f);
            _go = Kit.Obj(name, _m, mat, root, false);
            _go.transform.position = Vector3.zero; _go.transform.rotation = Quaternion.identity;
        }

        public void Begin() { _n = 0; }

        /// <summary>World position; along = stretch vector (zero: round sprite of the given size).</summary>
        public void Add(Vector3 p, float size, Color c, Vector3 along = default, float spin = 0f)
        {
            if (_n >= _max || size <= 0f || c.a <= .002f) return;
            var cam = Director.Eye; if (cam == null) return;
            Vector3 r, u;
            if (along.sqrMagnitude > 1e-6f) { u = along * .5f; r = Vector3.Cross(cam.position - p, along).normalized * size * .5f; }
            else { float a = Mathf.Cos(spin) * size * .5f, b = Mathf.Sin(spin) * size * .5f; r = cam.right * a + cam.up * b; u = cam.up * a - cam.right * b; }
            int k = 4 * _n++;
            _v[k] = p - r - u; _v[k + 1] = p + r - u; _v[k + 2] = p + r + u; _v[k + 3] = p - r + u;
            _c[k] = _c[k + 1] = _c[k + 2] = _c[k + 3] = c;
        }

        public void Line(Vector3 a, Vector3 b, float w, Color c) => Add((a + b) * .5f, w, c, b - a);

        public void End()
        {
            if (_n == 0 && _last == 0) return;
            for (int i = _n * 4; i < _last * 4; i++) _v[i] = Vector3.zero;
            _last = _n;
            _m.vertices = _v; _m.colors = _c; _m.bounds = new Bounds(Vector3.zero, Vector3.one * 6000f);
        }
    }

    /// <summary>A figure from a .tyrm file with its own joints.</summary>
    internal sealed class Actor : IBody
    {
        public GameObject Go { get; }
        public void Drop() { }
        public readonly TyrModel M;
        readonly Transform[] _j;

        public Actor(TyrModel m, Transform parent)
        {
            M = m;
            Go = new GameObject("film_" + m.Name); Go.transform.SetParent(parent, false);
            _j = new Transform[m.JointCount];
            for (int i = 0; i < _j.Length; i++) _j[i] = new GameObject(m.JointNames[i]).transform;
            for (int i = 0; i < _j.Length; i++) _j[i].SetParent(m.Parents[i] >= 0 ? _j[m.Parents[i]] : Go.transform, false);
            var r = Go.AddComponent<SkinnedMeshRenderer>();
            r.bones = _j; r.sharedMesh = m.Mesh; r.sharedMaterials = m.Materials; r.updateWhenOffscreen = true; r.rootBone = _j[0];
            r.shadowCastingMode = ShadowCastingMode.On;
            Apply(m.Rest, 0, m.Rest, 0, 0f);
        }

        void Apply(float[] a, int ia, float[] b, int ib, float w)
        {
            for (int j = 0; j < _j.Length; j++)
            {
                int o = ia + j * 10, q = ib + j * 10;
                var p = Vector3.Lerp(new Vector3(a[o], a[o + 1], a[o + 2]), new Vector3(b[q], b[q + 1], b[q + 2]), w);
                var r = Quaternion.Slerp(new Quaternion(a[o + 3], a[o + 4], a[o + 5], a[o + 6]), new Quaternion(b[q + 3], b[q + 4], b[q + 5], b[q + 6]), w);
                _j[j].localPosition = p; _j[j].localRotation = r;
                _j[j].localScale = Vector3.Lerp(new Vector3(a[o + 7], a[o + 8], a[o + 9]), new Vector3(b[q + 7], b[q + 8], b[q + 9]), w);
            }
        }

        public void Pose(string clip, float t, bool loop = true)
        {
            if (clip == null || !M.Clips.TryGetValue(clip, out var c) || c.Frames < 1) return;
            float f = Mathf.Max(0, t) * c.Fps;
            int n = c.Frames, i = (int)f, k;
            float w = f - i;
            if (loop) { i %= n; k = (i + 1) % n; }
            else { if (i >= n - 1) { i = n - 1; w = 0; } k = Math.Min(i + 1, n - 1); }
            int s = M.JointCount * 10;
            Apply(c.Data, i * s, c.Data, k * s, w);
        }
    }

    /// <summary>Materials, pictures, lights and shared helpers.</summary>
    internal static class Kit
    {
        internal static readonly List<UnityEngine.Object> Made = new List<UnityEngine.Object>();
        static readonly Dictionary<string, Texture2D> Tex = new Dictionary<string, Texture2D>();
        static readonly Dictionary<string, Material> Donor = new Dictionary<string, Material>(), Stones = new Dictionary<string, Material>();
        static readonly Dictionary<string, TyrModel> Models = new Dictionary<string, TyrModel>();

        internal static float S(float a, float b, float t) { t = Mathf.Clamp01((t - a) / (b - a)); return t * t * (3 - 2 * t); }
        internal static float Lin(float a, float b, float t) => Mathf.Clamp01((t - a) / (b - a));
        internal static float Mix(float a, float b, float t) => a + (b - a) * t;
        internal static float Hit(float at, float decay, float t) => t < at ? 0f : Mathf.Exp(-(t - at) / decay);
        internal static float Rnd(int i) { float v = Mathf.Sin(i * 127.1f + 311.7f) * 43758.547f; return v - Mathf.Floor(v); }
        internal static float Wob(float t, float seed) => Mathf.PerlinNoise(t, seed * 7.31f) * 2 - 1;
        internal static float Flick(float t, int i) => .78f + .22f * Mathf.PerlinNoise(t * 7f, i * 3.7f) + .12f * Mathf.PerlinNoise(t * 19f, i * 5.1f);
        internal static Vector3 Ring(float r, float deg, float y = 0f) { float a = deg * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); }

        internal static T[] All<T>() where T : UnityEngine.Object
        {
            var l = new List<T>();
            foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<T>())) { var t = o.TryCast<T>(); if (t != null) l.Add(t); }
            return l.ToArray();
        }

        /// <summary>Height of the walkable ground: the terrain layer, else the lowest flat thing under the point.</summary>
        internal static float GroundAt(float x, float z, float fallback = 0f)
        {
            float best = float.MaxValue;
            foreach (var h in Physics.RaycastAll(new Vector3(x, 300, z), Vector3.down, 600f))
            {
                if (h.collider != null && h.collider.gameObject.layer == 8) return h.point.y;
                if (h.normal.y > .7f && h.point.y < best) best = h.point.y;
            }

            return best < float.MaxValue ? best : fallback;
        }

        internal static Texture2D T2(string n, bool linear = false, bool clamp = true)
        {
            if (Tex.TryGetValue(n, out var t) && t != null) return t;
            t = new Texture2D(2, 2, TextureFormat.RGBA32, true, linear) { name = "film_" + n, hideFlags = HideFlags.DontUnloadUnusedAsset };
            ImageConversion.LoadImage(t, File.ReadAllBytes(Path.Combine(Entry.Dir, "assets", "tex", n + ".png")), false);
            t.wrapMode = clamp ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; t.anisoLevel = 8;
            Made.Add(t);
            return Tex[n] = t;
        }

        /// <summary>A copy of one of the game's materials, found by name in memory.</summary>
        internal static Material From(string name)
        {
            if (!Donor.TryGetValue(name, out var d) || d == null)
            {
                d = null;
                foreach (var m in All<Material>()) if (m.name == name) { d = m; break; }
                if (d == null) throw new Exception("game material not loaded: " + name);
                Donor[name] = d;
            }

            var c = new Material(d) { name = "film_" + name, hideFlags = HideFlags.DontUnloadUnusedAsset };
            Made.Add(c);
            return c;
        }

        /// <summary>Additive light-emitting surface (the game's HDR particle shader); brightness does not depend on exposure.</summary>
        internal static Material Glow(string tex, Color c, float power, float soft = .6f)
        {
            var m = From("Flash_LensFlare_Base_Mat");
            m.SetTexture("Texture2D_8FEEBB68", T2(tex)); m.SetColor("_Color", c);
            m.SetFloat("_Emission_Intensity", power); m.SetFloat("SoftParticle_Distance", soft);
            return m;
        }

        internal static void Power(Material m, Color c, float p)
        {
            m.SetFloat("_Emission_Intensity", Mathf.Max(0, p));
            m.SetColor("_Color", c * Mathf.Clamp01(p));
        }

        internal static Material Lit(Color c, float smooth, float metal, string tex = null, bool cut = false)
        {
            var m = new Material(Shader.Find("HDRP/Lit")) { hideFlags = HideFlags.DontUnloadUnusedAsset };
            m.SetColor("_BaseColor", c); m.SetFloat("_Smoothness", smooth); m.SetFloat("_Metallic", metal);
            if (tex != null) m.SetTexture("_BaseColorMap", T2(tex, false, cut));
            if (cut) { m.SetFloat("_AlphaCutoffEnable", 1f); m.SetFloat("_AlphaCutoff", .5f); }
            HDMaterial.ValidateMaterial(m);
            Made.Add(m);
            return m;
        }

        /// <summary>lime, basalt, obsidian or iron with normal and mask map on the game's unit shader; plain when none is loaded.</summary>
        internal static Material Stone(string n)
        {
            if (Stones.TryGetValue(n, out var m) && m != null) return m;
            var u = Mat.AnyUnitMaterial();
            if (u == null) { Entry.Note("no unit material: plain " + n); return Lit(Color.white, n == "obsidian" ? .75f : n == "iron" ? .5f : .25f, 0f, n + "_c"); }
            m = Mat.FromUnit(u, T2(n + "_c", false, false), T2(n + "_n", true, false), T2(n + "_m", true, false));
            Made.Add(m);
            return Stones[n] = m;
        }

        /// <summary>"csm/cultist" = packs' out/models/cultist, copied to assets/models/csm by the packaging script.</summary>
        /// <summary>The picture with its bare metal painted: grey takes the colour, gold, parchment and cloth keep theirs.</summary>
        static Texture2D Dyed(Texture src, Color c)
        {
            int w = Math.Min(1024, src.width), h = Math.Min(1024, src.height); var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var old = RenderTexture.active; Graphics.Blit(src, rt); RenderTexture.active = rt;
            var t = new Texture2D(w, h, TextureFormat.RGBA32, true, false) { name = src.name + "_dyed", wrapMode = src.wrapMode, hideFlags = HideFlags.DontUnloadUnusedAsset }; t.ReadPixels(new Rect(0, 0, w, h), 0, 0, false); RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt);
            Color32[] px = t.GetPixels32(0); for (int i = 0; i < px.Length; i++)
            {
                float r = px[i].r / 255f, g = px[i].g / 255f, b = px[i].b / 255f, hi = Mathf.Max(r, Mathf.Max(g, b)), lo = Mathf.Min(r, Mathf.Min(g, b)), sat = hi < .02f ? 0 : (hi - lo) / hi, k = c.a > 1 ? 1 : c.a * Mathf.Clamp01(1.35f - sat * 2.6f), v = c.a > 1 ? Mathf.Min(.42f, (r + g + b) / 3f) * 1.5f : (r + g + b) / 3f * 2.1f; // alpha 2 = all of it, badges too
                px[i] = new Color32((byte)(255 * Mathf.Clamp01(Mathf.Lerp(r, v * Mathf.Sqrt(c.r), k))), (byte)(255 * Mathf.Clamp01(Mathf.Lerp(g, v * Mathf.Sqrt(c.g), k))), (byte)(255 * Mathf.Clamp01(Mathf.Lerp(b, v * Mathf.Sqrt(c.b), k))), px[i].a);
            }

            t.SetPixels32(px, 0); t.Apply(true, false); Made.Add(t); return t;
        }

        internal static TyrModel Model(string id, Color? tint = null)
        {
            var key = tint.HasValue ? id + tint : id;
            if (Models.TryGetValue(key, out var m)) return m;
            m = TyrModel.Load(Path.Combine(Entry.Dir, "assets", "models", id + ".tyrm"));
            m.Build();
            var tmp = new GameObject("film_tmp");
            m.UseUnitShader(tmp);
            UnityEngine.Object.Destroy(tmp);
            if (tint.HasValue)
                foreach (var x in m.Materials) if (x != null && x.HasProperty("_BaseColorMap")) { var t = x.GetTexture("_BaseColorMap"); if (t != null) x.SetTexture("_BaseColorMap", Dyed(t, tint.Value)); }
            return Models[key] = m;
        }

        internal static GameObject Obj(string name, Mesh mesh, Material mat, Transform parent, bool shadow = true)
        {
            var g = new GameObject("film_" + name);
            g.transform.SetParent(parent, false);
            g.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = shadow ? ShadowCastingMode.On : ShadowCastingMode.Off; r.receiveShadows = shadow;
            Made.Add(mesh);
            return g;
        }

        internal static Transform Card(string n, Material m, float w, float h, Transform parent, float pivot = .5f)
        {
            var b = new MB();
            float y0 = -h * pivot, y1 = h * (1 - pivot);
            b.Quad2(new Vector3(-w / 2, y0, 0), new Vector3(w / 2, y0, 0), new Vector3(w / 2, y1, 0), new Vector3(-w / 2, y1, 0),
                new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) });
            return Obj(n, b.Build(n), m, parent, false).transform;
        }

        internal static (Light l, HDAdditionalLightData h) Light(string name, Transform parent, bool spot, float range, bool shadow, float volumetric, float angle, int res)
        {
            var g = new GameObject("film_light_" + name);
            g.transform.SetParent(parent, false);
            var l = g.AddComponent<Light>(); var h = g.AddComponent<HDAdditionalLightData>();
            HDAdditionalLightData.InitDefaultHDAdditionalLightData(h);
            l.type = spot ? LightType.Spot : LightType.Point; l.lightUnit = UnityEngine.Rendering.LightUnit.Candela; l.useColorTemperature = false; l.range = range;
            h.affectsVolumetric = volumetric > 0f; h.volumetricDimmer = volumetric;
            h.fadeDistance = 3000f; h.volumetricFadeDistance = 3000f; h.shadowFadeDistance = 3000f; h.shapeRadius = .12f;
            if (spot) { l.spotAngle = angle; l.innerSpotAngle = angle * .5f; }
            if (shadow)
            {
                l.shadows = LightShadows.Soft; h.EnableShadows(true); h.SetShadowResolutionOverride(true); h.SetShadowResolution(res);
                h.shadowNearPlane = .15f; h.shadowUpdateMode = ShadowUpdateMode.EveryFrame;
            }

            l.enabled = false;
            return (l, h);
        }

        internal static void Drop()
        {
            foreach (var m in Made) if (m != null) UnityEngine.Object.Destroy(m);
            Made.Clear(); Tex.Clear(); Donor.Clear(); Stones.Clear(); Models.Clear();
        }
    }
}
