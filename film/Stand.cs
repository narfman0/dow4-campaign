using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using KingArt.BattleLib.Factions;
using KingArt.Data;
using Assets.Code.Gameplay.Puppet;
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
    /// assets/standins.json says who stands in: {"inq/chaplain": {"find": ["spm_chaplainuniq"], "slot": 1, "scale": 1, "stone": "obsidian"}};
    /// "find" are beginnings of the game's model ids, first match wins; "slot" the player whose colours it wears; "stone"
    /// makes a statue: of saints, and of everyone who has fallen. The model comes from the game's own factory, as its strike force screen does it: take one, switch its animator on, play a clip.
    /// (Its Preload takes a generic struct of structs, which crashes the game when called from here.)
    /// </summary>
    internal sealed class Stand : IBody
    {
        sealed class Kind
        {
            internal string Id; internal ModelDescriptor What; internal AnimationClip Idle, Fight; internal bool Asked, Failed; internal bool Told; internal int Bodies; internal string StoneOf, IdlePath; internal int Slot = 1; internal float Scale = 1; internal ModelData Data; internal readonly List<Stand> Wait = new List<Stand>();
        }

        static readonly Dictionary<string, Kind> Kinds = new Dictionary<string, Kind>(StringComparer.Ordinal); static JsonDocument _table;
        static IModelFactory Factory => KingArt.GameCore.ServiceLocator.GetService<IModelFactory>();
        readonly Kind _k; readonly float _phase; readonly int _turn = _made % 12; bool _seen; int _tries; ModelInstance _in; AnimationClip _now; static int _made;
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
            var e = _table.RootElement.GetProperty(model); var k = new Kind { Scale = Entry.Num(e, "scale", 1), StoneOf = Entry.Str(e, "stone", null), IdlePath = Entry.Str(e, "idle", null), Slot = (int)Entry.Num(e, "slot", 1) };
            foreach (var want in e.GetProperty("find").EnumerateArray())
            {
                var w = want.GetString();
                foreach (var d in AbstractScriptableData<ModelData>.AllEntries()) if (d.Identifier != null && d.Identifier.StartsWith(w, StringComparison.Ordinal) && Better(d.Identifier, k.Id)) { k.Id = d.Identifier; k.Data = d; }
                if (k.Id != null) { k.What = new ModelDescriptor(k.Data, true); break; }
                VehicleData v = null; foreach (var d in AbstractScriptableData<VehicleData>.AllEntries()) if (d.Identifier != null && d.Identifier.StartsWith(w, StringComparison.Ordinal) && Better(d.Identifier, k.Id)) { k.Id = d.Identifier; v = d; }
                if (k.Id != null) { k.What = new ModelDescriptor(v); break; }
            }

            k.Failed = k.Id == null; if (k.Failed) { var like = e.GetProperty("find")[0].GetString().Split('_').Last(); Entry.Note($"ids like {like}: " + string.Join(" ", Ids().Where(x => x.Contains(like)).Take(20))); } Entry.Note($"figure {model}: {(k.Failed ? "the game has nobody for it" : "the game's " + k.Id)}"); return k;
        }

        static IEnumerable<string> Ids()
        {
            var all = new List<string>(); foreach (var d in AbstractScriptableData<ModelData>.AllEntries()) if (d.Identifier != null) all.Add("M:" + d.Identifier); foreach (var d in AbstractScriptableData<VehicleData>.AllEntries()) if (d.Identifier != null) all.Add("V:" + d.Identifier); return all;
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
                        // one step a frame, each announced: a mistake here ends the game without a word
                        k.Asked = true; Entry.Note($"figure {k.Id}: {k.Wait.Count} wanted, looking for its idle clip"); if (k.Data != null) { var s = Idles(k.Data); k.Idle = Clip(s?.DefaultIdle) ?? Clip(s?.CombatIdle); k.Fight = Clip(s?.CombatIdle) ?? k.Idle; }
                        if (k.Idle == null && k.IdlePath != null) { Entry.Note($"figure {k.Id}: no idle set (animations {(k.Data?.Animations == null ? "-" : "there")}), loading {k.IdlePath}"); k.Idle = k.Fight = ByPath(k.IdlePath); } // heroes keep their clips elsewhere
                        Entry.Note($"figure {k.Id}: idle {(k.Idle == null ? "-" : k.Idle.name)}"); return;
                    }

                    for (; left > 0 && k.Wait.Count > 0; left--) { var s = k.Wait[k.Wait.Count - 1]; k.Wait.RemoveAt(k.Wait.Count - 1); if (s.Go != null) s.Take(); }
                    if (k.Wait.Count == 0) Entry.Note($"figure {k.Id}: all here ({_made} bodies)");
                }
                catch (Exception e) { k.Failed = true; Entry.Note($"figure {k.Id}: {e}"); }
            }
        }

        /// <summary>A model shows nothing until its detail level is loaded; for units on the map the game sees to that every frame.</summary>
        void Detail()
        {
            if (_seen || _in == null || Time.frameCount % 12 != _turn) return; _tries++; _seen = _in.UpdateLOD(_k.Wait.Count + _k.Bodies > 12 ? VisibilityLOD.High : VisibilityLOD.Highest);
            if (_seen && !_k.Told || _tries == 40) { _k.Told = true; string what = ""; foreach (var r in Go.GetComponentsInChildren<Renderer>(true)) { var sk = r.TryCast<SkinnedMeshRenderer>(); what += $" [{r.name} on {r.enabled && r.gameObject.activeInHierarchy} layer {r.gameObject.layer} mesh {(sk != null ? sk.sharedMesh == null ? "-" : sk.sharedMesh.name : "?")} {(r.sharedMaterial == null ? "-" : r.sharedMaterial.shader.name)}]"; if (what.Length > 700) break; } Entry.Note($"figure {_k.Id}: detail {(_seen ? "there" : "MISSING")} after {_tries} looks, {_in.LODLevel}:{what}"); }
            if (_seen) Paint();
        }


        /// <summary>Heroes have no plain animation set, only one per combat style.</summary>
        static IdleSet Idles(ModelData d)
        {
            foreach (var type in new[] { KingArt.BattleLib.Data.AnimationSetType.Default, KingArt.BattleLib.Data.AnimationSetType.CombatStyle })
                try { var a = d.HasAnimationSet(type) ? d.GetAnimationSet(type) : null; if (a?.Standing?.Idles != null) return a.Standing.Idles; } catch (Exception e) { Entry.Note($"animations of {d.Identifier} ({type}): {e.Message.Split('\n')[0]}"); }
            return d.Animations?.Standing?.Idles;
        }

        static AnimationClip ByPath(string path)
        {
            try { var h = UnityEngine.AddressableAssets.Addressables.LoadAssetAsync<AnimationClip>((Il2CppSystem.Object)path); var c = h.WaitForCompletion(); if (c == null) Entry.Note("no clip at " + path); return c; } catch (Exception e) { Entry.Note($"clip {path}: {e.Message}"); return null; }
        }

        static AnimationClip Clip(Assets.Code.Animation.AssetReferenceAnimationClip r)
        {
            try { if (r == null) return null; var c = r.GetClip(); return c != null ? c : r.LoadClipAsync().WaitForCompletion(); } catch (Exception e) { Entry.Note("clip: " + e.Message); return null; }
        }

        void Take()
        {
            bool first = _made++ == 0; if (first) Entry.Note("the first body: asking"); _in = KingArt.Entities.PuppetFactory.Instance.GetPuppet(_k.What, -1, (BattleSlotId)_k.Slot); if (first) Entry.Note("the first body: here"); var t = _in.transform; t.SetParent(Go.transform, false); t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one * _k.Scale; t.gameObject.SetActive(true);
            _in.WithAnimator(true, true, false, false, false); if (first) Entry.Note("the first body: animator on");
            _k.Bodies++;
        }

        readonly List<(Renderer, Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Material>)> _own = new List<(Renderer, Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<Material>)>();

        void Paint()
        {
            if (_k.StoneOf == null) return;
            foreach (var r in Go.GetComponentsInChildren<Renderer>(true))
            {
                _own.Add((r, r.sharedMaterials));
                if (_k.StoneOf != null) { var n = r.sharedMaterials.Length; var m = new Material[n]; for (int i = 0; i < n; i++) m[i] = Kit.Stone(_k.StoneOf); r.sharedMaterials = m; }
            }
        }

        int _down = -1; const float Tall = 2.3f, Back = .42f; // of the game's marines: height, and how far they reach behind the spine

        /// <summary>The dead: the game's figures come without a death we could stop, so they are laid on their backs and held still.</summary>
        bool Lie(bool dead)
        {
            if (!dead && _down < 0) return false; var t = _in.transform; var a = Go.GetComponentInChildren<Animator>(true);
            if (!dead) { _down = -1; t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; if (a != null) a.enabled = true; return false; }
            if (_down < 0) { t.localRotation = Quaternion.Euler(-90, 0, 0); t.localPosition = new Vector3(0, Back * _k.Scale, Tall / 2 * _k.Scale); }
            if (++_down == 20 && a != null) a.enabled = false; // the idle clip has set the limbs by now
            return _down > 20;
        }

        public void Pose(string clip, float t, bool loop = true)
        {
            if (_in == null) return; Detail(); if (Lie(clip != null && clip.StartsWith("die", StringComparison.Ordinal))) return; var want = clip != null && clip.StartsWith("melee", StringComparison.Ordinal) ? _k.Fight : _k.Idle;
            if (want == null || want == _now) return; _now = want; _in.Animator?.PlayLooping(want, _phase % Mathf.Max(.1f, want.length), -1, .9f, -1);
        }

        public void Drop()
        {
            var body = _in; _in = null; if (body == null) return;
            try
            {
                if (Go == null || body.transform == null) return; // the game took the map down first and the body with it
                // the game hands this body to a unit later: it must not still be a statue
                foreach (var (r, m) in _own) if (r != null) r.sharedMaterials = m;
                var a = Go.GetComponentInChildren<Animator>(true); if (a != null) a.enabled = true;
                body.transform.localRotation = Quaternion.identity; body.transform.localScale = Vector3.one; Factory?.ReturnInstance(body);
            }
            catch (Exception e) { Entry.Note("figure back: " + e.Message.Split('\n')[0]); }
            finally { _own.Clear(); }
        }

        internal static void Clear() { Kinds.Clear(); _made = 0; _table?.Dispose(); _table = null; }
    }
}
