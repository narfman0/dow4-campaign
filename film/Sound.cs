using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using System.Threading;
using KingArt.Audio;
using UnityEngine;
using UnityEngine.Audio;

namespace DoW4Film
{
    /// <summary>
    /// The sound of the films: one finished stereo mix per film and one clip per talk during play, made by tools/film_sound.py into
    /// sound/&lt;mission&gt;/ beside this DLL, with index.json {"films": {name: file}, "talks": {name: file}}; film.json says which number a talk has in this build.
    /// A mix follows the film's own clock. While it plays, the game's music, atmosphere and battle are turned down; the player's
    /// volume sliders (master, cutscenes, dialogue) still count. A film without a file is silent, as before.
    /// </summary>
    internal static class Sound
    {
        sealed class Track
        {
            internal string File; internal AudioClip Clip; internal int Filled, Total, Ch = 2, Rate = 48000; internal volatile bool Failed; internal bool Asked;
            internal readonly ConcurrentQueue<float[]> Ready = new ConcurrentQueue<float[]>(); internal volatile bool Open; internal volatile int Alive = 1;
            internal bool Whole => Clip != null && Filled >= Total;
        }

        static readonly Dictionary<string, Track> Films = new Dictionary<string, Track>(StringComparer.Ordinal);
        static readonly Dictionary<int, Track> Talks = new Dictionary<int, Track>();
        static readonly List<Track> All = new List<Track>();
        static readonly string[] Hushed = { "Music_Settings_Volume", "InGameSFX_Settings_Volume", "Atmo_Settings_Volume", "VO_Gameplay_Settings_Volume", "VO_Dialog_Settings_Volume" };
        static readonly Dictionary<string, float> _was = new Dictionary<string, float>(StringComparer.Ordinal);
        static AudioSource _film, _talk; static Track _now, _said; static int _talkDone; static float _hush; static bool _groups, _listen, _keepMusic; static int _jumps; static float _worst; static int _even; static float _last, _lost;

        internal static void Load(string mission, Transform root, JsonElement film)
        {
            var dir = Path.Combine(Entry.Dir, "sound", mission); var index = Path.Combine(dir, "index.json"); if (!File.Exists(index)) { Entry.Note("no sound for " + mission); return; }
            using var doc = JsonDocument.Parse(File.ReadAllText(index));
            _keepMusic = doc.RootElement.TryGetProperty("keepMusic", out var km) && km.GetBoolean(); // a mix without a score: the game's own music plays on
            Track Add(string f) { var t = new Track { File = Path.Combine(dir, f) }; All.Add(t); return t; }
            if (doc.RootElement.TryGetProperty("films", out var fs)) foreach (var f in fs.EnumerateObject()) Films[f.Name] = Add(f.Value.GetString());
            if (doc.RootElement.TryGetProperty("talks", out var ts)) foreach (var t in ts.EnumerateObject())
            {
                if (film.TryGetProperty("talks", out var ids) && ids.TryGetProperty(t.Name, out var id)) Talks[id.GetInt32()] = Add(t.Value.GetString()); else Entry.Note("sound for a talk this mission does not have: " + t.Name);
            }
            _film = Source("film_sound", root); _talk = Source("film_talk", root); _groups = false; Entry.Note($"sound: {Films.Count} films, {Talks.Count} talks");
        }

        static AudioSource Source(string name, Transform root)
        {
            var s = new GameObject(name).AddComponent<AudioSource>(); s.transform.SetParent(root, false); s.playOnAwake = false; s.spatialBlend = 0f; s.priority = 0; s.ignoreListenerPause = true; s.bypassReverbZones = true; s.dopplerLevel = 0f; return s;
        }

        internal static void Drop()
        {
            Hush(0f, true); foreach (var t in All) { t.Alive = 0; if (t.Clip != null) UnityEngine.Object.Destroy(t.Clip); }
            All.Clear(); Films.Clear(); Talks.Clear(); _now = _said = null; _film = _talk = null; _talkDone = 0;
        }

        /// <summary>Every frame: which film runs and where it is (null: none), and which talk the game plays.</summary>
        internal static void Tick(string film, float t, bool running, int talk, float talkAt)
        {
            if (_film == null) return; Groups(); Pump(film); if (_listen && AudioManager.Mixer is { } mix) { mix.SetFloat("Cutscene_Settings_Volume", 0f); if (_hush <= 0f) mix.SetFloat("VO_Dialog_Settings_Volume", 0f); }
            Track want = null; if (film != null) Films.TryGetValue(film, out want);
            Hush(Mathf.MoveTowards(_hush, want != null || _now != null && _film.isPlaying ? 1f : 0f, Time.unscaledDeltaTime / (want != null ? .35f : 1.5f)), false);
            // a film that ran to its end may ring on for the few seconds its mix is longer; a skipped one is cut off
            bool ring = want == null && _now != null && _film.isPlaying && _now.Clip != null && _now.Clip.length - _last < 6f;
            if (want != _now && !ring) { if (_now != null) Entry.Note($"sound of {Path.GetFileName(_now.File)} ends: {_jumps} jumps, never more than {_worst:0.00} s off"); _film.Stop(); _film.clip = null; _film.pitch = 1f; _now = want; _jumps = 0; _worst = _lost = 0f; }
            if (_now != null && !ring) { Follow(_film, _now, t, running); if (want != null) _last = t; }
            if (talk == 0) { _talkDone = 0; if (_said != null) { _talk.Stop(); _said = null; } }
            else if (talk != _talkDone && Talks.TryGetValue(talk, out var w))
            {
                Ask(w); if (w.Whole) { _said = w; _talkDone = talk; _talk.clip = w.Clip; _talk.Play(); _talk.time = Mathf.Clamp(talkAt, 0, w.Clip.length - .05f); Entry.Note("talk " + Path.GetFileName(w.File)); }
            }
        }

        static void Follow(AudioSource s, Track w, float t, bool running)
        {
            if (w.Clip == null || w.Filled < w.Total && w.Filled < (t + 2f) * w.Rate) return; // still loading
            if (!running || t >= w.Clip.length - .05f) { if (s.isPlaying) s.Pause(); return; }
            // the first second of a film stutters while the light and the place are swapped: come in, softly, when it runs evenly
            if (s.clip != w.Clip) { _even = Time.unscaledDeltaTime < .07f ? _even + 1 : 0; if (_even < 8 && t < 2.5f) return; _even = 0; s.volume = 0f; s.clip = w.Clip; s.Play(); s.time = t; Entry.Note($"sound of {Path.GetFileName(w.File)} from {t:0.00}"); return; }
            if (!s.isPlaying) { s.Play(); s.time = t; return; }
            if (s.volume < 1f) s.volume = Mathf.Min(1f, s.volume + Time.unscaledDeltaTime / .4f);
            // the picture's clock counts. After a hitch the sound walks back to it, up to 3 % faster or slower;
            // it only jumps when it is far off and stays there, not for one long frame
            float off = s.time - t; s.pitch = Mathf.Abs(off) < .03f ? 1f : 1f - Mathf.Clamp(off * .3f, -.03f, .03f);
            _lost = Mathf.Abs(off) > .7f ? _lost + Time.unscaledDeltaTime : 0f;
            if (_lost > .4f) { _lost = 0f; s.time = t; if (_jumps++ < 8) Entry.Note($"sound was {off:0.00} s off at {t:0.0}: jumped"); }
            if (Mathf.Abs(off) > _worst) _worst = Mathf.Abs(off);
        }

        // ---------------------------------------------------------------- the game's mixer
        static void Groups()
        {
            if (_groups) return; var m = AudioManager.Mixer; if (m == null) return; _groups = true; AudioMixerGroup cut = null, vo = null; var names = new List<string>();
            foreach (var g in m.FindMatchingGroups("")) { names.Add(g.name); var n = g.name.ToLowerInvariant(); if (cut == null && n.Contains("cutscene")) cut = g; if (vo == null && n.Contains("dialog")) vo = g; }
            _film.outputAudioMixerGroup = cut; _talk.outputAudioMixerGroup = vo ?? cut; Entry.Note($"mixer groups: {string.Join(", ", names)}; films on {(cut == null ? "-" : cut.name)}, talk on {(vo == null ? "-" : vo.name)}");
            // Tests run with the master volume at 0, which the game multiplies into every one of these. tools/hear.sh has the game on a
            // silent output and asks for a run that can be recorded: our two at full, the game's own a little lower, to be hushed by Hush.
            _listen = File.Exists(Path.Combine(Entry.Dir, "listen")); if (_listen) foreach (var n in Hushed) if (n != "VO_Dialog_Settings_Volume") m.SetFloat(n, -6f);
        }

        static void Hush(float to, bool atOnce)
        {
            var m = AudioManager.Mixer; if (m == null || to == _hush && !atOnce) return;
            foreach (var n in Hushed)
            {
                if (_keepMusic && n == "Music_Settings_Volume") continue;
                if (_hush <= 0f && to > 0f && m.GetFloat(n, out var v)) _was[n] = v;
                if (_was.TryGetValue(n, out var w)) m.SetFloat(n, to <= 0f ? w : Mathf.Max(-80f, w - 80f * Mathf.Pow(to, 1.5f)));
            }

            _hush = to; if (to <= 0f) _was.Clear();
        }

        // ---------------------------------------------------------------- loading: decoded on another thread, handed over in pieces
        static void Pump(string film)
        {
            // the running film first, then one after the other in the mission's order
            if (film != null && Films.TryGetValue(film, out var f)) Ask(f); bool busy = false; foreach (var t in All) if (t.Asked && !t.Whole && !t.Failed) busy = true;
            if (!busy) foreach (var t in All) if (!t.Asked) { Ask(t); break; }
            foreach (var t in All)
            {
                if (!t.Asked || t.Whole || t.Failed || !t.Open) continue;
                if (t.Clip == null) { t.Clip = AudioClip.Create(Path.GetFileName(t.File), t.Total, t.Ch, t.Rate, false); t.Clip.hideFlags = HideFlags.DontUnloadUnusedAsset; }
                for (int i = 0; i < 2 && t.Ready.TryDequeue(out var b); i++) { t.Clip.SetData(b, t.Filled); t.Filled += b.Length / t.Ch; }
            }
        }

        static void Ask(Track t)
        {
            if (t.Asked) return; t.Asked = true;
            ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    using var r = new NVorbis.VorbisReader(t.File); t.Ch = r.Channels; t.Rate = r.SampleRate; t.Total = (int)r.TotalSamples; t.Open = true; int left = t.Total * t.Ch;
                    while (left > 0 && t.Alive == 1)
                    {
                        while (t.Ready.Count > 12 && t.Alive == 1) Thread.Sleep(5);
                        var b = new float[Math.Min(left, t.Rate * t.Ch)]; int n = 0; while (n < b.Length) { int k = r.ReadSamples(b, n, b.Length - n); if (k <= 0) break; n += k; }
                        t.Ready.Enqueue(b); left -= b.Length; // a short file ends in silence
                    }
                }
                catch (Exception e) { t.Failed = true; Entry.Note($"sound {t.File}: {e.Message}"); }
            });
        }
    }
}
