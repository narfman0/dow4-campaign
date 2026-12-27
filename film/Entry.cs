using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text.Json;
using UnityEngine;

namespace DoW4Film
{
    /// <summary>
    /// The film engine, loaded (and in a workshop session reloaded) by plugin/FilmHost.cs. A mission's film.json lies beside its
    /// stage.json: "sets" (places with buildings, figures, lights, effects), "films" (one per cutscene timeline: shots, tracks, clips) and
    /// "cues" (what holds between films). With a folder "cmd" beside the DLL, text files in it are commands: see Command.
    /// </summary>
    public static class Entry
    {
        internal static string Dir, Maps; internal static Action<string> Note; static string _file; static DateTime _stamp; static int _frame, _wait; static readonly Queue<string> Todo = new Queue<string>(); static Texture3D _noise; static bool _shop; static int _rec = -1; internal static bool Recording => _rec >= 0;

        public static void Start(string dir, string maps, Action<string> note) { Dir = dir; Maps = maps; Note = note; _shop = Directory.Exists(Path.Combine(dir, "cmd")); }
        public static void Stop() { Director.Unload(); if (_noise != null) UnityEngine.Object.Destroy(_noise); }
        public static void Before() => Director.Before();
        public static void Late() => Director.Late();
        public static void Cue(string id, bool atOnce) => Director.Cue(id, atOnce);

        public static void Tick()
        {
            Director.Tick(); if (!_shop) return; if (_rec >= 0) Frame();
            if (_frame++ % 30 == 0) { if (_file != null && File.Exists(_file) && File.GetLastWriteTimeUtc(_file) != _stamp) { Note("film.json changed: reloading"); Director.Unload(); } foreach (var f in Directory.GetFiles(Path.Combine(Dir, "cmd"), "*.txt").OrderBy(x => x)) { foreach (var l in File.ReadAllLines(f)) if (l.Trim() != "") Todo.Enqueue(l.Trim()); File.Delete(f); } }
            if (_rec >= 0) return; if (_wait > 0) { _wait--; return; } if (Todo.Count == 0) return; var line = Todo.Dequeue(); try { Command(line.Split(' ', StringSplitOptions.RemoveEmptyEntries)); } catch (Exception e) { Note(line + ": " + e); }
        }

        /// <summary>film name second (a still) | play name [second] | rec name fps [from] [to] (every frame as a picture, at even steps, silent) | let | cam x height y pitch yaw fov | wait frames | shot name | cue id | ground x y | mark</summary>
        static void Command(string[] w)
        {
            float F(int i) => float.Parse(w[i], CultureInfo.InvariantCulture);
            switch (w[0])
            {
                case "film": Director.Free = false; Director.Force(w[1], F(2)); break;
                case "let": Director.Let(); break;
                case "play": Director.Play(w[1], w.Length > 2 ? F(2) : 0f); break;
                case "rec": _rec = 0; Time.captureDeltaTime = 1f / F(2); Directory.CreateDirectory(Path.Combine(Dir, "frames")); Director.Play(w[1], w.Length > 3 ? F(3) : 0f); _recTo = w.Length > 4 ? F(4) : 9999f; Frame(); break;
                case "cam": Director.Free = true; Director.FreePos = new Vector3(F(1), F(2), F(3)); Director.FreeRot = new Vector3(F(4), F(5), 0); Director.FreeFov = F(6); break;
                case "wait": _wait = int.Parse(w[1]); break;
                case "shot": ScreenCapture.CaptureScreenshot(Path.Combine(Dir, "shots", w[1] + ".png")); Note("shot " + w[1]); _wait = 4; break;
                case "cue": Director.Cue(w[1], false); break;
                case "ground": Note($"ground {w[1]} {w[2]}: {Kit.GroundAt(F(1), F(2), -999):0.00}"); break;
                case "set": Director.Override[w[1]] = w.Skip(2).Select(x => float.Parse(x, CultureInfo.InvariantCulture)).ToArray(); break;
                case "unset": if (w.Length > 1) Director.Override.Remove(w[1]); else Director.Override.Clear(); break;
                case "hud": foreach (var c in Kit.All<Canvas>()) if (c.isRootCanvas) c.enabled = w[1] == "on"; foreach (var d in Kit.All<UnityEngine.UIElements.UIDocument>()) if (d.rootVisualElement != null) d.rootVisualElement.visible = w[1] == "on"; break;
                case "lights":
                    foreach (var l in Kit.All<Light>()) if (l.isActiveAndEnabled && l.name.StartsWith("film_", StringComparison.Ordinal)) { var h = l.GetComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>(); Note($"light {l.name} {l.type} {l.intensity:0} {l.lightUnit} range {l.range:0} at {l.transform.position} layers {l.renderingLayerMask} {(h == null ? "no HD data" : $"hd {h.lightDimmer:0.00} fade {h.fadeDistance:0} vol {h.volumetricDimmer:0.0}")} shadows {l.shadows} cull {l.cullingMask}"); }
                    break;
                case "shader": { var m = Kit.Model(w[1]).Materials[0]; var s = m.shader; for (int i = 0; i < s.GetPropertyCount(); i++) { var t = s.GetPropertyType(i); var n = s.GetPropertyName(i); if (t == UnityEngine.Rendering.ShaderPropertyType.Texture) { var x = m.GetTexture(n); if (x != null) Note($"tex {n} = {x.name} {x.width}"); } else if (t == UnityEngine.Rendering.ShaderPropertyType.Color) Note($"color {n} = {m.GetColor(n)}"); else Note($"num {n} = {m.GetFloat(n)}"); } } break;
                case "near": // near x y radius: what the map has there
                    foreach (var r in Kit.All<Renderer>().Where(r => r.enabled && !r.transform.root.name.StartsWith("film_", StringComparison.Ordinal) && Mathf.Abs(r.bounds.center.x - F(1)) < F(3) + r.bounds.extents.x && Mathf.Abs(r.bounds.center.z - F(2)) < F(3) + r.bounds.extents.z && r.bounds.max.y > .5f).OrderByDescending(r => r.bounds.size.magnitude).Take(40)) Note($"near {r.GetIl2CppType().Name} {r.name} < {r.transform.parent?.name} size {r.bounds.size} at {r.bounds.center} off {r.forceRenderingOff}");
                    break;
                case "passes":
                    foreach (var v in Kit.All<UnityEngine.Rendering.HighDefinition.CustomPassVolume>()) { var names = ""; for (int i = 0; i < v.customPasses.Count; i++) { var p = v.customPasses[i]; names += $" [{p.name} {p.GetIl2CppType().Name} on {p.enabled}]"; } Note($"pass {v.name} active {v.isActiveAndEnabled} {v.injectionPoint} global {v.isGlobal}{names}"); }
                    break;
                case "pass": foreach (var v in Kit.All<UnityEngine.Rendering.HighDefinition.CustomPassVolume>()) for (int i = 0; i < v.customPasses.Count; i++) if (v.customPasses[i].name.Contains(w[1])) v.customPasses[i].enabled = w[2] == "on"; break;
                case "mark": Note("mark"); break;
                default: Note("? " + w[0]); break;
            }
        }

        static float _recTo;
        static void Frame()
        {
            if (Director.Clock >= 0 && Director.Clock < _recTo) { ScreenCapture.CaptureScreenshot(Path.Combine(Dir, "frames", $"f{_rec++:00000}.png")); return; }
            Note($"recorded {_rec} frames"); _rec = -1; Time.captureDeltaTime = 0f; Director.Let();
        }

        internal static IEnumerable<string> Missions() => Directory.Exists(Maps) ? Directory.GetDirectories(Maps).Where(d => File.Exists(Path.Combine(d, "film.json"))).Select(Path.GetFileName) : new string[0];
        internal static string FilmFile(string mission) { var f = Path.Combine(Maps, mission, "film.json"); return File.Exists(f) ? f : null; }
        internal static void Stamp(string file) { _file = file; _stamp = File.GetLastWriteTimeUtc(file); }

        internal static Texture3D Noise()
        {
            if (_noise != null) return _noise; var raw = File.ReadAllBytes(Path.Combine(Dir, "assets", "tex", "fog32.raw")); var px = new Color32[raw.Length]; for (int i = 0; i < px.Length; i++) px[i] = new Color32(255, 255, 255, raw[i]);
            _noise = new Texture3D(32, 32, 32, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Repeat, hideFlags = HideFlags.DontUnloadUnusedAsset }; _noise.SetPixels32(px); _noise.Apply(false, false); return _noise;
        }

        internal static bool Has(JsonElement e, string k) => e.TryGetProperty(k, out _);
        internal static float Num(JsonElement e, string k, float d) => e.TryGetProperty(k, out var v) ? v.ValueKind == JsonValueKind.True ? 1f : v.ValueKind == JsonValueKind.False ? 0f : v.GetSingle() : d;
        internal static string Str(JsonElement e, string k, string d) => e.TryGetProperty(k, out var v) ? v.GetString() : d;
        internal static Vector3 Vec(JsonElement v, Vector3 d) { int n = v.GetArrayLength(); return new Vector3(v[0].GetSingle(), n > 1 ? v[1].GetSingle() : 0, n > 2 ? v[2].GetSingle() : 0); }
        internal static Vector3 Vec(JsonElement e, string k, Vector3 d) => e.TryGetProperty(k, out var v) ? Vec(v, d) : d;
        internal static Color Col(JsonElement e, string k, Color d) => e.TryGetProperty(k, out var v) ? new Color(v[0].GetSingle(), v[1].GetSingle(), v[2].GetSingle(), 1f) : d;
    }
}
