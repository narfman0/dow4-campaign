using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Assets.Code.Lighting;
using HarmonyLib;
using KingArt.BattleLib.BattlePlan;
using KingArt.Lights.Public;

namespace DoW4Campaign
{
    /// <summary>
    /// What a mission needs beyond the game's own script actions, read from maps/&lt;scenario&gt;/stage.json:
    ///   "packs": {"4": "csm"}   which slot plays a faction pack; handed to the DoW4 Factions plugin through
    ///                           AppDomain data "dow4.mission.packs" (scenario id -> "4:csm,2:dae"), no reference needed
    ///   "cues":  {"cue_...": {"light": "Night", "sun": 40, "seconds": 20}}
    ///   "names": {"speaker_chaplain": "Chaplain Ossian"}   who speaks, instead of the game's own character of that portrait
    /// A cue is a bool global variable of the mission. When the script sets it, the cue plays here, and every listener in
    /// AppDomain data "dow4.cue.listeners" (List&lt;Action&lt;string, bool&gt;&gt;: name, true = catching up after a load) hears its name.
    /// </summary>
    internal static class Stage
    {
        sealed class Cue
        {
            internal string Light;
            internal float? Sun;
            internal float Seconds;
        }

        static readonly Dictionary<string, Cue> Cues = new Dictionary<string, Cue>(StringComparer.Ordinal);
        static readonly List<string> Order = new List<string>();
        static readonly HashSet<string> Played = new HashSet<string>(StringComparer.Ordinal);
        static readonly List<Action<string, bool>> Listeners = new List<Action<string, bool>>();
        static readonly Dictionary<string, Dictionary<string, string>> Names = new Dictionary<string, Dictionary<string, string>>(StringComparer.Ordinal);
        static Dictionary<string, string> _names;
        static IntPtr _battle;
        static int _frame, _errors;
        static bool _first;
        static float _sunFrom, _sunTo, _sunStart, _sunSeconds, _sunUntil = -1;

        internal static void Read(string maps)
        {
            var packs = new Dictionary<string, string>(StringComparer.Ordinal);
            if (Directory.Exists(maps))
            {
                foreach (var dir in Directory.GetDirectories(maps))
                {
                    var file = Path.Combine(dir, "stage.json");
                    if (!File.Exists(file)) continue;
                    try
                    {
                        using var doc = JsonDocument.Parse(File.ReadAllText(file));
                        if (doc.RootElement.TryGetProperty("packs", out var p))
                        {
                            var pairs = new List<string>();
                            foreach (var s in p.EnumerateObject()) pairs.Add(s.Name + ":" + s.Value.GetString());
                            if (pairs.Count > 0) packs[Path.GetFileName(dir)] = string.Join(",", pairs);
                        }

                        if (doc.RootElement.TryGetProperty("names", out var names))
                        {
                            var who = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                            foreach (var n in names.EnumerateObject()) who[n.Name] = n.Value.GetString();
                            Names[Path.GetFileName(dir)] = who;
                        }

                        if (doc.RootElement.TryGetProperty("cues", out var cues))
                            foreach (var c in cues.EnumerateObject())
                            {
                                Cues[c.Name] = new Cue
                                {
                                    Light = c.Value.TryGetProperty("light", out var l) ? l.GetString() : null,
                                    Sun = c.Value.TryGetProperty("sun", out var s) ? s.GetSingle() : (float?)null,
                                    Seconds = c.Value.TryGetProperty("seconds", out var t) ? t.GetSingle() : 0f,
                                };
                                Order.Add(c.Name);
                            }
                    }
                    catch (Exception e)
                    {
                        Plugin.L.LogError("stage.json of " + Path.GetFileName(dir) + " could not be used: " + e.Message);
                    }
                }
            }

            AppDomain.CurrentDomain.SetData("dow4.mission.packs", packs);
            AppDomain.CurrentDomain.SetData("dow4.cue.listeners", Listeners);
            Plugin.L.LogInfo($"stage: {packs.Count} missions with faction packs, {Cues.Count} cues");
        }

        internal static void Arm(Harmony h)
        {
            if (Cues.Count == 0 && Names.Count == 0) return;
            h.Patch(AccessTools.Method(typeof(KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour), "Update"),
                postfix: new HarmonyMethod(typeof(Stage), nameof(Tick)));
        }

        public static void Tick()
        {
            if (_errors > 5) return;
            try
            {
                MoveSun();
                if (_frame++ % 10 == 0) Look();
            }
            catch (Exception e)
            {
                _errors++;
                Plugin.L.LogError("stage: " + e);
            }
        }

        /// <summary>The name of a speaker in the mission that is running, or null: the game's own missions keep their characters.</summary>
        internal static string Speaker(string key) => _names != null && _names.TryGetValue(key, out var name) ? name : null;

        static void Look()
        {
            var battle = KingArt.BattleLib.Battle.Instance;
            var plan = battle == null ? null : KingArt.BattleLib.Battle.BattlePlanSystem;
            if (plan == null)
            {
                _battle = IntPtr.Zero;
                _names = null;
                _sunUntil = -1;
                return;
            }

            if (battle.Pointer != _battle)
            {
                _battle = battle.Pointer;
                _first = true;
                Played.Clear();
                _names = null;
                // the compiler marks a mission with a variable "film_<scenario>"
                foreach (var m in Names)
                    if (plan.TryGetGlobalVarialbe("film_" + m.Key, out var mark) && mark != null) _names = m.Value;
            }

            var set = new HashSet<string>(StringComparer.Ordinal);
            // ask by name: GetAllGlobalVariables lists the plan's starting values, not the running ones
            foreach (var id in Order)
                if (plan.TryGetGlobalVarialbe(id, out var v) && v?.Value?.TryCast<BooleanScriptingVariableValue>()?.Value == true) set.Add(id);

            foreach (var id in Order)
            {
                if (!set.Contains(id) || !Played.Add(id)) continue;
                // cues already set when the battle is first seen come from a save: straight to their end, in the mission's order
                Play(id, Cues[id], _first);
            }

            _first = false;
        }

        static void Play(string id, Cue c, bool atOnce)
        {
            Plugin.L.LogInfo($"cue {id}{(atOnce ? " (at once)" : "")}: light {c.Light ?? "-"}, sun {(c.Sun.HasValue ? c.Sun.Value.ToString("0") : "-")} in {c.Seconds:0} s; sun is at {LightRotation.Rotation:0}");
            var now = UnityEngine.Time.unscaledTime;
            if (c.Light != null)
            {
                var sun = _sunUntil >= now ? _sunTo : LightRotation.Rotation;
                SetLight(c.Light);
                // the new preset's sun starts at the scenario's angle: hold the one we had
                if (!c.Sun.HasValue) Turn(sun, sun, 0f, now);
            }

            if (c.Sun.HasValue) Turn(LightRotation.Rotation, c.Sun.Value, atOnce ? 0f : c.Seconds, now);
            foreach (var l in Listeners.ToArray())
            {
                try { l(id, atOnce); }
                catch (Exception e) { Plugin.L.LogError("cue listener: " + e.Message); }
            }
        }

        static void Turn(float from, float to, float seconds, float now)
        {
            _sunFrom = from;
            _sunTo = to;
            _sunStart = now;
            _sunSeconds = seconds;
            _sunUntil = now + seconds + 1f;
        }

        static void MoveSun()
        {
            var now = UnityEngine.Time.unscaledTime;
            if (now > _sunUntil) return;
            var t = _sunSeconds <= 0f ? 1f : Math.Min(1f, (now - _sunStart) / _sunSeconds);
            LightRotation.ApplyRotation(_sunFrom + (_sunTo - _sunFrom) * t);
        }

        static void SetLight(string name)
        {
            if (!Enum.TryParse<SceneLighting>(name, out var light))
            {
                Plugin.L.LogError("no lighting called " + name);
                return;
            }

            LightingScenarioHandler.LoadLighting(light);
        }
    }
}
