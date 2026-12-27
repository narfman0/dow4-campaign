using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using HarmonyLib;

namespace DoW4Campaign
{
    /// <summary>
    /// Runs the film engine (film/DoW4Film.dll beside this plugin): once a frame, around the game's camera update, and for every cue.
    /// When a folder film/cmd exists (a workshop session, tools/boxlive.sh), a newer DLL is swapped in while the game runs.
    /// </summary>
    internal static class FilmHost
    {
        static string _dir, _dll, _maps;
        static DateTime _stamp;
        static int _frame, _errors;
        static bool _shop;
        static Action _tick, _before, _late, _stop;
        static Action<string, bool> _cue;

        internal static void Arm(Harmony h, string dir, string maps)
        {
            _dir = dir; _maps = maps; _dll = Path.Combine(dir, "DoW4Film.dll");
            if (!File.Exists(_dll)) return;
            _shop = Directory.Exists(Path.Combine(dir, "cmd"));
            h.Patch(AccessTools.Method(typeof(KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour), "Update"), postfix: new HarmonyMethod(typeof(FilmHost), nameof(Tick)));
            h.Patch(AccessTools.Method(typeof(KingArt.Cameras.RTS.RTSCamera), "OnLateUpdate"), prefix: new HarmonyMethod(typeof(FilmHost), nameof(Before)), postfix: new HarmonyMethod(typeof(FilmHost), nameof(Late)));
            if (AppDomain.CurrentDomain.GetData("dow4.cue.listeners") is List<Action<string, bool>> l) l.Add((id, now) => Run(() => _cue?.Invoke(id, now), "cue"));
            Plugin.L.LogInfo("film engine armed" + (_shop ? " (workshop)" : ""));
        }

        public static void Tick() { if (_frame++ % 30 == 0) Look(); Run(_tick, "tick"); }
        public static void Before() => Run(_before, "before");
        public static void Late() => Run(_late, "late");

        static void Run(Action a, string what)
        {
            if (a == null || _errors > 20) return;
            try { a(); }
            catch (Exception e) { _errors++; Note(what + ": " + e); }
        }

        static void Look()
        {
            if (_tick != null && !_shop) return;
            try
            {
                var t = File.GetLastWriteTimeUtc(_dll);
                if (t == _stamp) return;
                _stamp = t;
                var bytes = File.ReadAllBytes(_dll);
                try { _stop?.Invoke(); } catch (Exception e) { Note("stop: " + e); }
                _errors = 0;
                var type = Assembly.Load(bytes).GetType("DoW4Film.Entry", true);
                Action Get(string n) => (Action)Delegate.CreateDelegate(typeof(Action), type.GetMethod(n));
                type.GetMethod("Start").Invoke(null, new object[] { _dir, _maps, (Action<string>)Note });
                _stop = Get("Stop"); _before = Get("Before"); _late = Get("Late"); _tick = Get("Tick");
                _cue = (Action<string, bool>)Delegate.CreateDelegate(typeof(Action<string, bool>), type.GetMethod("Cue"));
                Note("loaded build of " + t.ToLocalTime().ToString("HH:mm:ss"));
            }
            catch (Exception e) { Note("load: " + e); _errors = 99; }
        }

        static void Note(string s) => File.AppendAllText(Path.Combine(_dir, "log.txt"), DateTime.Now.ToString("HH:mm:ss ") + s + "\n");
    }
}
