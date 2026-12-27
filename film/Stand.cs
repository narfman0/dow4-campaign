using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using KingArt.BattleLib.Factions;
using KingArt.Data;
using KingArt.Dow.Pool;
using UnityEngine;

namespace DoW4Film
{
    /// <summary>One body in a film: ours from a .tyrm file (Actor) or one of the game's own (Stand).</summary>
    internal interface IBody
    {
        GameObject Go { get; }
        void Pose(string clip, float t, bool loop = true);
        void Drop();
    }

    /// <summary>
    /// The game's own figures for films, where a mission names a model whose file is not installed: a download holds no models. The table
    /// assets/standins.json says who stands in: {"inq/chaplain": {"find": ["spm_chaplainuniq"], "slot": 1, "scale": 1, "dark": .3, "stone": false}};
    /// "find" are beginnings of the game's model ids, first match wins; "slot" the player whose colours it wears; "dark" dims its paint;
    /// "stone" makes a statue. The model comes from the game's own factory, as its strike force screen does it: preload, take, play a clip.
    /// </summary>
    internal sealed class Stand : IBody
    {
        sealed class Kind
        {
            internal string Id; internal ModelDescriptor What; internal FactionSchemeID Scheme; internal Il2CppSystem.Threading.Tasks.Task Load; internal AnimationClip Idle, Fight; internal bool Asked, Failed, Stone; internal float Scale = 1, Dark = 1; internal ModelData Data; internal readonly List<Stand> Wait = new List<Stand>();
        }

        static readonly Dictionary<string, Kind> Kinds = new Dictionary<string, Kind>(StringComparer.Ordinal); static JsonDocument _table;
        static IModelFactory Factory => KingArt.GameCore.ServiceLocator.GetService<IModelFactory>();
        readonly Kind _k; readonly float _phase; ModelInstance _in; AnimationClip _now; static int _made;
        public GameObject Go { get; }

        internal static bool Knows(string model)
        {
            if (_table == null) { var f = Path.Combine(Entry.Dir, "assets", "standins.json"); _table = JsonDocument.Parse(File.Exists(f) ? File.ReadAllText(f) : "{}"); }
            return _table.RootElement.TryGetProperty(model, out _);
        }

        internal Stand(string model, Transform parent, float phase)
        {
            Go = new GameObject("film_stand_" + model); Go.transform.SetParent(parent, false); _phase = phase;
            if (!Kinds.TryGetValue(model, out _k)) Kinds[model] = _k = Find(model); _k.Wait.Add(this);
        }

        static Kind Find(string model)
        {
            var e = _table.RootElement.GetProperty(model); var k = new Kind { Scale = Entry.Num(e, "scale", 1), Dark = Entry.Num(e, "dark", 1), Stone = Entry.Num(e, "stone", 0) > 0, Scheme = new FactionSchemeID((int)Entry.Num(e, "slot", 1), false) };
            foreach (var want in e.GetProperty("find").EnumerateArray())
            {
                var w = want.GetString();
                foreach (var d in AbstractScriptableData<ModelData>.AllEntries()) if (d.Identifier != null && d.Identifier.StartsWith(w, StringComparison.Ordinal) && Better(d.Identifier, k.Id)) { k.Id = d.Identifier; k.Data = d; }
                if (k.Id != null) { k.What = new ModelDescriptor(k.Data, true); break; }
                VehicleData v = null; foreach (var d in AbstractScriptableData<VehicleData>.AllEntries()) if (d.Identifier != null && d.Identifier.StartsWith(w, StringComparison.Ordinal) && Better(d.Identifier, k.Id)) { k.Id = d.Identifier; v = d; }
                if (k.Id != null) { k.What = new ModelDescriptor(v); break; }
            }

            k.Failed = k.Id == null; Entry.Note($"figure {model}: {(k.Failed ? "the game has nobody for it" : "the game's " + k.Id)}"); return k;
        }

        static bool Better(string id, string than) => than == null || id.Length < than.Length || id.Length == than.Length && string.CompareOrdinal(id, than) < 0;

        /// <summary>Every frame while a mission is loaded: asks for the models, then hands out a few bodies a frame.</summary>
        internal static void Tick()
        {
            int left = 6;
            foreach (var k in Kinds.Values)
            {
                if (k.Failed || k.Wait.Count == 0) continue;
                try
                {
                    if (!k.Asked)
                    {
                        k.Asked = true; k.Load = Factory.Preload(new InstancePreloadRequest<FactionSchemeID, ModelDescriptor>(k.Scheme, k.What, k.Wait.Count, "film"), VisibilityLOD.Highest);
                        if (k.Data != null) { var s = k.Data.Animations?.Standing?.Idles; k.Idle = Clip(s?.DefaultIdle) ?? Clip(s?.CombatIdle); k.Fight = Clip(s?.CombatIdle) ?? k.Idle; }
                        Entry.Note($"figure {k.Id}: {k.Wait.Count} asked for, idle {(k.Idle == null ? "-" : k.Idle.name)}"); return;
                    }

                    if (!k.Load.IsCompleted) continue; if (k.Load.IsFaulted) { k.Failed = true; Entry.Note($"figure {k.Id}: {k.Load.Exception?.Message}"); continue; }
                    for (; left > 0 && k.Wait.Count > 0; left--) { var s = k.Wait[k.Wait.Count - 1]; k.Wait.RemoveAt(k.Wait.Count - 1); if (s.Go != null) s.Take(); }
                    if (k.Wait.Count == 0) Entry.Note($"figure {k.Id}: all here ({_made} bodies)");
                }
                catch (Exception e) { k.Failed = true; Entry.Note($"figure {k.Id}: {e}"); }
            }
        }

        static AnimationClip Clip(Assets.Code.Animation.AssetReferenceAnimationClip r)
        {
            try { if (r == null) return null; var c = r.GetClip(); return c != null ? c : r.LoadClipAsync().WaitForCompletion(); } catch (Exception e) { Entry.Note("clip: " + e.Message); return null; }
        }

        void Take()
        {
            _in = Factory.GetInstance(_k.What, _k.Scheme, -1); _made++; var t = _in.transform; t.SetParent(Go.transform, false); t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one * _k.Scale; t.gameObject.SetActive(true);
            _in.WithAnimator(true, true, false, false, false);
            foreach (var r in Go.GetComponentsInChildren<Renderer>(true))
            {
                if (_k.Stone) { var n = r.sharedMaterials.Length; var m = new Material[n]; for (int i = 0; i < n; i++) m[i] = Kit.Stone("stone"); r.sharedMaterials = m; }
                else if (_k.Dark < 1) { var b = new MaterialPropertyBlock(); b.SetColor("_BaseColor", new Color(_k.Dark, _k.Dark * .8f, _k.Dark * .75f, 1)); r.SetPropertyBlock(b); }
            }
        }

        public void Pose(string clip, float t, bool loop = true)
        {
            if (_in == null) return; var want = clip != null && (clip.StartsWith("melee", StringComparison.Ordinal) || clip.StartsWith("die", StringComparison.Ordinal)) ? _k.Fight : _k.Idle;
            if (want == null || want == _now) return; _now = want; _in.Animator?.PlayLooping(want, _phase % Mathf.Max(.1f, want.length), -1, .9f, -1);
        }

        public void Drop()
        {
            if (_in == null) return; try { Factory?.ReturnInstance(_in); } catch (Exception e) { Entry.Note("figure back: " + e.Message); } _in = null;
        }

        internal static void Clear() { Kinds.Clear(); _made = 0; _table?.Dispose(); _table = null; }
    }
}
