using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Assets.Code.BattlePlan;
using Assets.Code.Lighting;
using KingArt.Lights.Public;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;

namespace DoW4Film
{
    /// <summary>A line of keys [second, value...]; eased between keys unless "lin" is set. Two keys at one time make a jump.</summary>
    internal sealed class Track
    {
        readonly float[][] _k; readonly bool _lin;
        internal Track(JsonElement e)
        {
            if (e.ValueKind == JsonValueKind.Object) { _lin = true; e = e.GetProperty("lin"); }
            _k = e.EnumerateArray().Select(k => k.EnumerateArray().Select(v => v.GetSingle()).ToArray()).ToArray();
        }

        internal float[] At(float t)
        {
            int n = _k.Length, i = n - 1;
            while (i > 0 && _k[i][0] > t) i--;
            var a = _k[i]; var r = new float[a.Length - 1];
            if (t <= a[0] || i == n - 1) { Array.Copy(a, 1, r, 0, r.Length); return r; }
            var b = _k[i + 1]; float u = (t - a[0]) / Mathf.Max(1e-4f, b[0] - a[0]); if (!_lin) u = u * u * (3 - 2 * u);
            for (int j = 0; j < r.Length; j++) r[j] = a[j + 1] + (b[j + 1] - a[j + 1]) * u;
            return r;
        }
    }

    internal sealed class Shot
    {
        internal float T, End; internal string In; internal Vector3[] P, L; internal float[] Fov, Roll, Focus; internal float Shake, Ease;

        static Vector3 Along(Vector3[] v, float u)
        {
            if (v.Length == 1) return v[0];
            if (v.Length == 2) return Vector3.Lerp(v[0], v[1], u);
            float f = u * (v.Length - 1); int i = Math.Min((int)f, v.Length - 2); f -= i;
            Vector3 a = v[Math.Max(0, i - 1)], b = v[i], c = v[i + 1], d = v[Math.Min(v.Length - 1, i + 2)];
            return .5f * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f);
        }

        internal float U(float t) { float u = Mathf.Clamp01((t - T) / Mathf.Max(.01f, End - T)); return Mathf.Lerp(u, u * u * (3 - 2 * u), Ease); }
        internal Vector3 Pos(float u) => Along(P, u);
        internal Vector3 Look(float u) => Along(L, u);
        internal static float Two(float[] v, float u) => v.Length == 1 ? v[0] : Mathf.Lerp(v[0], v[1], u);
    }

    internal sealed class FilmData
    {
        internal string Name; internal int Suid; internal float Length; internal bool Stay; internal string[] Sets; internal readonly List<Shot> Shots = new List<Shot>();
        internal readonly Dictionary<string, Track> Tracks = new Dictionary<string, Track>(StringComparer.Ordinal);
        internal readonly List<(float t, string item, string clip, float speed, bool loop)> Clips = new List<(float, string, string, float, bool)>();
        internal readonly List<(float t, string light)> Presets = new List<(float, string)>();
        internal readonly List<(float t, float power, float decay)> Hits = new List<(float, float, float)>();
    }

    /// <summary>A post-processing volume whose values are named; a name without a value this frame is left to the game.</summary>
    internal sealed class Grade
    {
        internal readonly Volume V; readonly VolumeProfile _p; readonly Dictionary<string, (Action<float[]> set, Action off)> _k = new Dictionary<string, (Action<float[]>, Action)>(StringComparer.Ordinal);

        T Add<T>() where T : VolumeComponent { var c = _p.Add(Il2CppInterop.Runtime.Il2CppType.Of<T>(), false).Cast<T>(); c.active = true; return c; }
        void One(string n, VolumeParameter<float> p, Action<bool> also = null) => _k[n] = (v => { p.overrideState = true; p.value = v[0]; also?.Invoke(true); }, () => { p.overrideState = false; also?.Invoke(false); });
        void Tint(string n, VolumeParameter<Color> p) => _k[n] = (v => { p.overrideState = true; p.value = new Color(v[0], v[1], v[2], 1); }, () => p.overrideState = false);
        static void On(VolumeParameter<bool> p, bool v) { p.overrideState = true; p.value = v; }
        static void On(VolumeParameter<float> p, float v) { p.overrideState = true; p.value = v; }

        internal Grade(string name, float priority, Transform root, bool rich)
        {
            var g = new GameObject("film_grade_" + name) { layer = Director.Layer }; g.transform.SetParent(root); V = g.AddComponent<Volume>(); V.isGlobal = true; V.priority = priority; V.weight = 0f;
            _p = ScriptableObject.CreateInstance(Il2CppInterop.Runtime.Il2CppType.Of<VolumeProfile>()).Cast<VolumeProfile>(); _p.name = "film_" + name; _p.hideFlags = HideFlags.DontUnloadUnusedAsset; V.sharedProfile = _p;
            var exp = Add<Exposure>(); _k["ev"] = (v => { exp.mode.overrideState = true; exp.mode.value = ExposureMode.Fixed; exp.fixedExposure.overrideState = true; exp.fixedExposure.value = v[0]; }, () => { exp.mode.overrideState = false; exp.fixedExposure.overrideState = false; });
            One("evcomp", exp.compensation);
            var fog = Add<Fog>(); One("fog", fog.meanFreePath, on => { fog.enabled.overrideState = on; fog.enabled.value = true; fog.enableVolumetricFog.overrideState = on; fog.enableVolumetricFog.value = true; }); Tint("fogcolor", fog.albedo); One("fogtop", fog.maximumHeight); One("fogbase", fog.baseHeight); One("foganiso", fog.anisotropy);
            var col = Add<ColorAdjustments>(); One("sat", col.saturation); One("con", col.contrast); Tint("tint", col.colorFilter); One("post", col.postExposure); One("hue", col.hueShift);
            var bloom = Add<Bloom>(); One("bloom", bloom.intensity, on => { bloom.scatter.overrideState = on; bloom.scatter.value = .72f; });
            var vig = Add<Vignette>(); One("vig", vig.intensity); var chroma = Add<ChromaticAberration>(); One("chroma", chroma.intensity); var grain = Add<FilmGrain>(); One("grain", grain.intensity); var lens = Add<LensDistortion>(); One("lens", lens.intensity);
            var hdri = Add<HDRISky>(); var pbs = Add<PhysicallyBasedSky>(); _k["sky"] = (v => { hdri.exposure.overrideState = true; hdri.exposure.value = v[0]; pbs.exposure.overrideState = true; pbs.exposure.value = v[0]; }, () => { hdri.exposure.overrideState = false; pbs.exposure.overrideState = false; });
            var ind = Add<IndirectLightingController>(); One("ambient", ind.indirectDiffuseLightingMultiplier); One("reflect", ind.reflectionLightingMultiplier);
            var dof = Add<DepthOfField>(); _k["focus"] = (v =>
            {
                float d = v[0], w = v.Length > 1 ? v[1] : 1f; dof.focusMode.overrideState = true; dof.focusMode.value = d <= 0 ? DepthOfFieldMode.Off : DepthOfFieldMode.Manual;
                On(dof.nearFocusStart, 0f); On(dof.nearFocusEnd, d * (1 - .45f * w)); On(dof.farFocusStart, d * (1 + .6f * w)); On(dof.farFocusEnd, d * (1 + 6f * w) + 12f);
            }, () => dof.focusMode.overrideState = false);
            if (!rich) return;
            var tone = Add<Tonemapping>(); tone.mode.overrideState = true; tone.mode.value = TonemappingMode.ACES;
            On(fog.depthExtent, 120f); On(fog.globalLightProbeDimmer, .5f); On(fog.multipleScatteringIntensity, .25f); On(fog.maxFogDistance, 1500f); On(fog.directionalLightsOnly, false); fog.denoisingMode.overrideState = true; fog.denoisingMode.value = FogDenoisingMode.Both;
            var cs = Add<ContactShadows>(); On(cs.enable, true); On(cs.length, .12f); On(cs.maxDistance, 80f); var sh = Add<HDShadowSettings>(); On(sh.maxShadowDistance, 220f);
            var ao = Add<ScreenSpaceAmbientOcclusion>(); On(ao.intensity, 1.5f); On(ao.radius, 2f); var split = Add<SplitToning>(); split.shadows.overrideState = true; split.shadows.value = new Color(.38f, .44f, .56f); split.highlights.overrideState = true; split.highlights.value = new Color(.58f, .50f, .44f); On(vig.smoothness, .45f);
        }

        internal void Apply(Dictionary<string, float[]> look) { foreach (var kv in _k) if (look.TryGetValue(kv.Key, out var v)) kv.Value.set(v); else kv.Value.off(); }
        internal bool Knows(string k) => _k.ContainsKey(k);
    }

    /// <summary>Plays the films of the running mission in step with the game's own cutscene timeline, and holds the light between them.</summary>
    internal static class Director
    {
        internal const int Layer = 29;
        internal static Transform Eye; internal static Transform Root => _root; static Camera _cam;
        static Transform _root; static Grade _base, _film; static IntPtr _battle;
        static readonly Dictionary<string, Set> Sets = new Dictionary<string, Set>(StringComparer.Ordinal); static readonly Dictionary<int, FilmData> Films = new Dictionary<int, FilmData>();
        static readonly Dictionary<string, JsonElement> Cues = new Dictionary<string, JsonElement>(StringComparer.Ordinal), Waiting = new Dictionary<string, JsonElement>(StringComparer.Ordinal);
        static readonly Dictionary<string, (float[] from, float[] to, float t0, float len)> Held = new Dictionary<string, (float[], float[], float, float)>(StringComparer.Ordinal);
        static readonly HashSet<string> Standing = new HashSet<string>(StringComparer.Ordinal);
        static FilmData _now; static float _t, _clock, _out; static int _done; static string _preset, _mission; static int _look;
        const float Calibration = .45f; internal static float Freeze = -1; internal static readonly Dictionary<string, float[]> Override = new Dictionary<string, float[]>(StringComparer.Ordinal); internal static bool Free; internal static Vector3 FreePos, FreeRot; internal static float FreeFov = 45;
        static Vector3 _savePos; static Quaternion _saveRot; static float _saveFov, _saveNear; static bool _moved;
        static Light _sun; static HDAdditionalLightData _sunH; static (float power, float temp, Color color, Quaternion rot, float vol) _sunWas; static bool _sunHeld;

        static Dictionary<string, float[]> _values = new Dictionary<string, float[]>(StringComparer.Ordinal);

        // ---------------------------------------------------------------- loading
        /// <summary>The mission is known by a variable "film_..." its compiler put into the battle plan.</summary>
        static void Watch()
        {
            var battle = KingArt.BattleLib.Battle.Instance; var plan = battle == null ? null : KingArt.BattleLib.Battle.BattlePlanSystem;
            if (plan == null || Camera.main == null) { if (_battle != IntPtr.Zero && plan == null) Unload(); return; }
            if (battle.Pointer == _battle) return;
            Unload(); _battle = battle.Pointer; foreach (var m in Entry.Missions()) if (plan.TryGetGlobalVarialbe("film_" + m, out var v) && v != null) { Load(m); return; }
            Entry.Note("a battle without films");
        }

        internal static void Load(string mission)
        {
            var file = Entry.FilmFile(mission); if (file == null) { Entry.Note("no film.json for " + mission); return; }
            _mission = mission; Entry.Stamp(file);
            var doc = JsonDocument.Parse(System.IO.File.ReadAllText(file)).RootElement.Clone();
            _root = new GameObject("film_root").transform; _base = new Grade("base", 4000, _root, false); _film = new Grade("film", 5000, _root, true);
            if (doc.TryGetProperty("sets", out var sets)) foreach (var s in sets.EnumerateObject()) Waiting[s.Name] = s.Value;
            if (doc.TryGetProperty("cues", out var cues)) foreach (var c in cues.EnumerateObject()) Cues[c.Name] = c.Value;
            if (doc.TryGetProperty("films", out var films)) foreach (var f in films.EnumerateObject()) { var d = Read(f.Name, f.Value); Films[d.Suid] = d; }
            if (doc.TryGetProperty("start", out var st)) Cue(st, true);
            try { Sound.Load(mission, _root, doc); } catch (Exception e) { Entry.Note("sound: " + e); }
            Entry.Note($"mission {mission}: {Waiting.Count} sets, {Films.Count} films, {Cues.Count} cues");
        }

        static FilmData Read(string name, JsonElement e)
        {
            var f = new FilmData { Name = name, Suid = (int)Entry.Num(e, "suid", 0), Length = Entry.Num(e, "length", 30), Stay = Entry.Num(e, "stay", 0) > 0, Sets = e.TryGetProperty("sets", out var s) ? s.EnumerateArray().Select(x => x.GetString()).ToArray() : new string[0] };
            var home = f.Sets.Length > 0 ? f.Sets[0] : null; float[] Fl(JsonElement x, string k, float d) => !x.TryGetProperty(k, out var v) ? new[] { d } : v.ValueKind == JsonValueKind.Number ? new[] { v.GetSingle() } : v.EnumerateArray().Select(y => y.GetSingle()).ToArray();
            Vector3[] Vs(JsonElement x, string k) { var v = x.GetProperty(k); return v[0].ValueKind == JsonValueKind.Number ? new[] { Entry.Vec(v, default) } : v.EnumerateArray().Select(y => Entry.Vec(y, default)).ToArray(); }
            foreach (var x in e.GetProperty("shots").EnumerateArray()) f.Shots.Add(new Shot { T = Entry.Num(x, "t", 0), In = Entry.Str(x, "in", home), P = Vs(x, "p"), L = Vs(x, "l"), Fov = Fl(x, "fov", 40), Roll = Fl(x, "roll", 0), Focus = Fl(x, "focus", 0), Shake = Entry.Num(x, "shake", .05f), Ease = Entry.Num(x, "ease", .55f) });
            for (int i = 0; i < f.Shots.Count; i++) f.Shots[i].End = i + 1 < f.Shots.Count ? f.Shots[i + 1].T : f.Length;
            if (e.TryGetProperty("tracks", out var tr)) foreach (var t in tr.EnumerateObject()) f.Tracks[t.Name] = new Track(t.Value);
            if (e.TryGetProperty("clips", out var cl)) foreach (var c in cl.EnumerateArray()) f.Clips.Add((c[0].GetSingle(), c[1].GetString(), c[2].GetString(), c.GetArrayLength() > 3 ? c[3].GetSingle() : 1f, c.GetArrayLength() <= 4 || c[4].GetInt32() > 0));
            if (e.TryGetProperty("presets", out var pr)) foreach (var p in pr.EnumerateArray()) f.Presets.Add((p[0].GetSingle(), p[1].GetString()));
            if (e.TryGetProperty("hits", out var hi)) foreach (var h in hi.EnumerateArray()) f.Hits.Add((h[0].GetSingle(), h[1].GetSingle(), h.GetArrayLength() > 2 ? h[2].GetSingle() : .6f));
            return f;
        }

        internal static void Unload()
        {
            if (_now != null) { _now = null; Back(); }
            // the game's own bodies go back to the game before their place is destroyed
            foreach (var s in Sets.Values) foreach (var i in s.Items.Values) if (i is Cast c) foreach (var w in c.Who) w.Drop(); Stand.Clear();
            Sound.Drop(); FreeSun(); foreach (var s in Sets.Values) if (s.Root != null) UnityEngine.Object.Destroy(s.Root.gameObject);
            Sets.Clear(); Waiting.Clear(); Films.Clear(); Cues.Clear(); Held.Clear(); Standing.Clear(); _values.Clear(); if (_root != null) UnityEngine.Object.Destroy(_root.gameObject); _root = null; _base = _film = null; _battle = IntPtr.Zero; _preset = null; _mission = null; Kit.Drop(); Overlays(true);
        }

        static Set Get(string name)
        {
            if (Sets.TryGetValue(name, out var s)) return s;
            if (!Waiting.TryGetValue(name, out var e)) { Entry.Note("no set " + name); return null; }
            Waiting.Remove(name); return Sets[name] = Set.Build(name, e);
        }

        // ---------------------------------------------------------------- cues: what holds between films
        internal static void Cue(string id, bool atOnce) { if (Cues.TryGetValue(id, out var c)) Cue(c, atOnce); }

        static void Cue(JsonElement c, bool atOnce)
        {
            float len = atOnce ? 0f : Entry.Num(c, "seconds", 0f);
            if (c.TryGetProperty("light", out var li)) { FreeSun(); _preset = li.GetString(); } // plugin/Stage.cs has just loaded it
            if (c.TryGetProperty("show", out var show)) foreach (var s in show.EnumerateArray()) Standing.Add(s.GetString());
            if (c.TryGetProperty("hide", out var hide)) foreach (var s in hide.EnumerateArray()) Standing.Remove(s.GetString());
            if (c.TryGetProperty("drop", out var drop)) foreach (var s in drop.EnumerateArray()) Held.Remove(s.GetString());
            if (c.TryGetProperty("hold", out var hold)) foreach (var h in hold.EnumerateObject())
            {
                var to = h.Value.ValueKind == JsonValueKind.Number ? new[] { h.Value.GetSingle() } : h.Value.EnumerateArray().Select(v => v.GetSingle()).ToArray();
                var from = Held.TryGetValue(h.Name, out var was) ? Now(was) : _values.TryGetValue(h.Name, out var v0) && _now == null ? v0 : to; Held[h.Name] = (from, to, _clock, len);
            }
        }

        static float[] Now((float[] from, float[] to, float t0, float len) h)
        {
            float u = h.len <= 0 ? 1 : Kit.S(h.t0, h.t0 + h.len, _clock); var r = new float[h.to.Length]; for (int i = 0; i < r.Length; i++) r[i] = Mathf.Lerp(i < h.from.Length ? h.from[i] : h.to[i], h.to[i], u); return r;
        }

        // ---------------------------------------------------------------- the frame
        internal static void Tick()
        {
            _clock += Mathf.Min(.1f, Time.deltaTime); if (_look++ % 10 == 0) Watch();
            if (_root == null) return;
            // build one waiting set per second so that nothing has to load inside a film
            if (_look % 60 == 30 && Waiting.Count > 0) Get(Waiting.Keys.First());
            if (KingArt.BattleLib.Battle.Instance == null) return; // the mission is being unloaded
            Stand.Tick(); Follow(); Hear();
        }

        /// <summary>The sound goes with the picture's clock; talk during play has its own clip.</summary>
        static void Hear()
        {
            var seq = KingArt.BattleLib.Battle.BattlePlanSystem?.TryCast<BattlePlanSystem>()?._currentTimelineSequence; bool on = seq != null && seq.IsPlaying && !seq._wasSkipped;
            Sound.Tick(_now?.Name, _t, _now != null && Freeze < 0 && !Entry.Recording && (Solo || on && !seq.IsPaused), on && _now == null ? seq.SUID : 0, on ? seq._seconds : 0);
        }

        /// <summary>Which timeline runs, and where it is.</summary>
        static void Follow()
        {
            if (Freeze >= 0) { if (_now != null) _t = Freeze; return; }
            if (Solo) { if (_now != null) { _t += Time.deltaTime; if (_t >= _now.Length) Let(); } return; }
            var plan = KingArt.BattleLib.Battle.BattlePlanSystem?.TryCast<BattlePlanSystem>(); var seq = plan?._currentTimelineSequence; FilmData f = null;
            if (seq != null && seq.IsPlaying && !seq._wasSkipped) Films.TryGetValue(seq.SUID, out f);
            if (f == null) _done = 0; else if (f.Suid == _done || !f.Stay && f == _now && _t >= f.Length) { _done = f.Suid; f = null; } // the timeline runs on while the camera goes home
            if (f != _now) { if (_now != null) Finish(); if (f != null) Begin(f); }
            if (_now == null) return;
            if (!seq.IsPaused) _t += Time.deltaTime;
            float s = seq._seconds; if (_t < s - 1.2f || _t > s + 2.2f) _t = s; // the game's own second counts; ours only fills it in
        }

        static void Begin(FilmData f)
        {
            Entry.Note($"film {f.Name} starts"); _now = f; _t = 0; _film.V.weight = 1f; foreach (var s in f.Sets) Get(s);
        }

        static void Finish()
        {
            var f = _now; Entry.Note($"film {f.Name} ends at {_t:0.0} of {f.Length:0}"); _now = null; _out = 1f;
            if (f.Presets.Count > 0) Preset(f.Presets[f.Presets.Count - 1].light);
            foreach (var s in Sets.Values) foreach (var i in s.Items.Values) i.Clip = null; Back();
        }

        internal static void Force(string film, float t)
        {
            var f = Films.Values.FirstOrDefault(x => x.Name == film); if (f == null) { Entry.Note("no film " + film); return; }
            if (_now != f) { if (_now != null) Finish(); Begin(f); } Freeze = _t = t;
        }

        /// <summary>A workshop runs a film by itself, without the mission's timeline.</summary>
        internal static void Play(string film, float t) { Free = false; Force(film, t); Freeze = -1; Solo = _now != null; }
        internal static bool Solo; internal static float Clock => _now != null ? _t : -1f;

        internal static void Let() { Solo = false; Freeze = -1; Free = false; if (_now != null) Finish(); }

        /// <summary>Runs before the game moves its camera: gives it back the camera it left.</summary>
        internal static void Before() { if (_moved && _cam != null) { var c = _cam.transform; c.localPosition = _savePos; c.localRotation = _saveRot; _cam.fieldOfView = _saveFov; _cam.nearClipPlane = _saveNear; } _moved = false; }
        static void Back() { Before(); }

        static readonly List<CustomPass> _passes = new List<CustomPass>(); static bool _overlays = true;

        /// <summary>The game marks units behind walls with their outline and darkens unexplored ground: not in a film.</summary>
        static void Overlays(bool on)
        {
            if (on == _overlays) return; _overlays = on; foreach (var p in _passes) if (p != null) p.enabled = true; _passes.Clear(); if (on) return;
            foreach (var v in Kit.All<CustomPassVolume>()) if (v != null && (v.name.StartsWith("Outline", StringComparison.Ordinal) || v.name.StartsWith("FogOfWar", StringComparison.Ordinal))) for (int i = 0; i < v.customPasses.Count; i++) { var p = v.customPasses[i]; if (p != null && p.enabled) { p.enabled = false; _passes.Add(p); } }
        }

        /// <summary>Runs after the game has moved its camera, last thing before the picture is drawn.</summary>
        internal static void Late()
        {
            if (_root == null) return; var cam = Camera.main; if (cam == null) return; Overlays(_now == null);
            if (cam != _cam) { _cam = cam; var hd = cam.GetComponent<HDAdditionalCameraData>(); if (hd != null) { var m = hd.volumeLayerMask; m.m_Mask |= 1 << Layer; hd.volumeLayerMask = m; } }
            Eye = cam.transform; var f = _now; float t = _t;

            // values: what the cues hold, then what the film says
            _values = new Dictionary<string, float[]>(StringComparer.Ordinal); foreach (var h in Held) _values[h.Key] = Now(h.Value); foreach (var kv in Override) _values[kv.Key] = kv.Value;
            _base.V.weight = 1f; _base.Apply(Looks()); float shock = 0;
            if (f != null)
            {
                foreach (var kv in f.Tracks) _values[kv.Key] = kv.Value.At(t); foreach (var kv in Override) _values[kv.Key] = kv.Value;
                foreach (var h in f.Hits) shock += h.power * Kit.Hit(h.t, h.decay, t);
                var look = Looks(); void Def(string k, params float[] v) { if (!look.ContainsKey(k)) look[k] = v; }
                Def("ev", 9f); Def("bloom", .25f); Def("vig", .3f); Def("grain", .12f); Def("con", 12f); Def("sat", 8f); Def("chroma", .05f); Def("lens", -.08f); Def("fogtop", _root.position.y + 60f); Def("fogbase", Ground());
                if (look.TryGetValue("ambient", out var amb)) look["ambient"] = new[] { amb[0] * .6f }; look["ev"] = new[] { look["ev"][0] - (_values.TryGetValue("cal", out var cal) ? cal[0] : Calibration) }; // the numbers in the story are made with tools/filmdraft.sh, which shows them brighter than the game does
                if (shock > .001f) { look["ev"] = new[] { look["ev"][0] - .3f * shock }; look["chroma"] = new[] { Mathf.Min(1, look["chroma"][0] + .5f * shock) }; look["lens"] = new[] { look["lens"][0] - .14f * Mathf.Min(1.5f, shock) }; }
                float black = _values.TryGetValue("black", out var bl) ? bl[0] : 0f, white = _values.TryGetValue("white", out var wh) ? wh[0] : 0f; if (black > 0 || white > 0) look["post"] = new[] { Mathf.Log(Mathf.Max(1 - black, .0004f), 2f) + white };
                string p = null; foreach (var x in f.Presets) if (x.t <= t) p = x.light; if (p != null) Preset(p);
                Aim(f, t, shock, look); _film.Apply(look); _film.V.weight = 1f;
            }
            else { _out = Mathf.Max(0, _out - Time.deltaTime / 1.2f); _film.V.weight = _out; }

            if (Free) { Save(); Eye.position = FreePos; Eye.rotation = Quaternion.Euler(FreeRot); _cam.fieldOfView = FreeFov; _cam.nearClipPlane = .1f; }
            Sun();
            foreach (var name in Standing.ToArray()) Get(name);
            foreach (var s in Sets.Values)
            {
                bool on = Standing.Contains(s.Name) || f != null && Array.IndexOf(f.Sets, s.Name) >= 0; if (s.Shown != on) s.Show(on); if (!on) continue;
                if (f != null) foreach (var c in f.Clips) if (c.t <= t && c.item.StartsWith(s.Name + ".", StringComparison.Ordinal) && s.Items.TryGetValue(c.item.Substring(s.Name.Length + 1), out var it)) { it.Clip = c.clip; it.ClipAt = c.t; it.ClipSpeed = c.speed; it.ClipLoop = c.loop; }
                foreach (var kv in s.Items)
                {
                    var i = kv.Value; i.V.Clear(); foreach (var d in i.Def) i.V[d.Key] = d.Value;
                    var head = s.Name + "." + kv.Key + "."; foreach (var v in _values) if (v.Key.StartsWith(head, StringComparison.Ordinal)) i.V[v.Key.Substring(head.Length)] = v.Value;
                    i.Frame(_clock, f != null ? t : -1);
                }
            }
        }

        static float Ground() { foreach (var s in Sets.Values) if (_now != null && _now.Sets.Length > 0 && s.Name == _now.Sets[0]) return s.Root.position.y - 1; return 0; }
        static Dictionary<string, float[]> Looks() { var r = new Dictionary<string, float[]>(StringComparer.Ordinal); foreach (var v in _values) if (v.Key.StartsWith("look.", StringComparison.Ordinal)) r[v.Key.Substring(5)] = v.Value; return r; }

        static void Save() { if (_moved) return; _savePos = Eye.localPosition; _saveRot = Eye.localRotation; _saveFov = _cam.fieldOfView; _saveNear = _cam.nearClipPlane; _moved = true; }

        static void Aim(FilmData f, float t, float shock, Dictionary<string, float[]> look)
        {
            Shot s = null; foreach (var x in f.Shots) if (x.T <= t || s == null) s = x; if (s == null) return; Save();
            var set = s.In == null ? null : Get(s.In); var r = set?.Root; Vector3 W(Vector3 v) => r != null ? r.TransformPoint(v) : new Vector3(v.x, v.z, v.y);
            float u = s.U(t), k = shock > .2f ? 9f : 1.1f, sh = s.Shake + shock; var p = W(s.Pos(u) + new Vector3(Kit.Wob(t * k, 1), Kit.Wob(t * k, 2), 0) * sh * .5f); var l = W(s.Look(u));
            float g = Kit.GroundAt(p.x, p.z, -1000); if (r != null && p.y < r.position.y + 3 && p.y < g + .25f && g < p.y + 3) p.y = g + .25f; // not through the floor
            Eye.position = p; Eye.rotation = Quaternion.LookRotation(l - p) * Quaternion.Euler(Kit.Wob(t * k, 3) * sh * 1.2f, Kit.Wob(t * k, 4) * sh * 1.2f, Shot.Two(s.Roll, u) + Kit.Wob(t * k * .7f, 5) * sh * 1.5f); _cam.fieldOfView = Shot.Two(s.Fov, u); _cam.nearClipPlane = .1f;
            float fo = Shot.Two(s.Focus, u); if (!look.ContainsKey("focus")) look["focus"] = new[] { fo < 0 ? (l - p).magnitude : fo, 1f };
        }

        // ---------------------------------------------------------------- the game's sun
        static void Preset(string name)
        {
            if (_preset == name || !Enum.TryParse<SceneLighting>(name, out var l)) return;
            FreeSun(); _preset = name; LightingScenarioHandler.LoadLighting(l); Entry.Note("lighting " + name);
        }

        static void FreeSun()
        {
            if (_sunHeld && _sun != null) { _sun.intensity = _sunWas.power; _sun.colorTemperature = _sunWas.temp; _sun.color = _sunWas.color; _sun.transform.rotation = _sunWas.rot; if (_sunH != null) _sunH.volumetricDimmer = _sunWas.vol; }
            _sunHeld = false; _sun = null; _sunH = null;
        }

        static void Sun()
        {
            bool want = _values.Keys.Any(k => k.StartsWith("sun.", StringComparison.Ordinal)); if (!want) { if (_sunHeld) FreeSun(); return; }
            if (_sun == null || !_sun.gameObject.activeInHierarchy)
            {
                _sunHeld = false; _sun = null; float best = 0; foreach (var l in Kit.All<Light>()) if (l.type == LightType.Directional && l.enabled && l.gameObject.activeInHierarchy && l.intensity > best) { best = l.intensity; _sun = l; }
                if (_sun == null) return; _sunH = _sun.GetComponent<HDAdditionalLightData>(); _sunWas = (_sun.intensity, _sun.colorTemperature, _sun.color, _sun.transform.rotation, _sunH == null ? 1 : _sunH.volumetricDimmer); _sunHeld = true; Entry.Note($"sun {_sun.name}: {_sun.intensity:0} at {_sun.transform.eulerAngles}");
            }

            float Val(string k, float d) => _values.TryGetValue("sun." + k, out var v) ? v[0] : d;
            if (_values.ContainsKey("sun.yaw") || _values.ContainsKey("sun.high")) _sun.transform.rotation = Quaternion.Euler(Val("high", _sunWas.rot.eulerAngles.x), Val("yaw", _sunWas.rot.eulerAngles.y), 0);
            _sun.intensity = Val("power", _sunWas.power); _sun.colorTemperature = Val("temp", _sunWas.temp); if (_values.TryGetValue("sun.color", out var c)) _sun.color = new Color(c[0], c[1], c[2]); if (_sunH != null) _sunH.volumetricDimmer = Val("vol", _sunWas.vol);
        }
    }
}
