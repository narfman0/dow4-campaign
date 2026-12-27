using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using UnityEngine;

namespace DoW4Film
{
    /// <summary>The names Shapes.cs calls, writing down what would be shown instead of showing it.</summary>
    static class Kit
    {
        internal static readonly List<(string name, Mesh m, string mat, Transform at)> Out = new List<(string, Mesh, string, Transform)>();
        internal static float Rnd(int i) { float v = Mathf.Sin(i * 127.1f + 311.7f) * 43758.547f; return v - Mathf.Floor(v); }
        internal static Vector3 Ring(float r, float deg, float y = 0f) { float a = deg * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); }
        internal static GameObject Obj(string n, Mesh m, Material mat, Transform p, bool shadow = true) { var g = new GameObject(n); g.transform.SetParent(p, false); Out.Add((n, m, mat.name, g.transform)); return g; }
        internal static Material Stone(string n) => new Material { name = n };
        internal static Material Lit(Color c, float s, float m, string tex = null, bool cut = false) => new Material { name = tex == null ? "wax" : tex.Replace("_c", "") };
        internal static Material Glow(string tex, Color c, float p, float soft = 0) => new Material { name = "glow:" + tex };
        internal static Transform Card(string n, Material m, float w, float h, Transform p, float pivot = .5f)
        { var b = new MB(); float y0 = -h * pivot, y1 = h * (1 - pivot); b.Quad2(new Vector3(-w / 2, y0, 0), new Vector3(w / 2, y0, 0), new Vector3(w / 2, y1, 0), new Vector3(-w / 2, y1, 0), new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }); return Obj(n, b.Build(n), m, p, false).transform; }
    }

    static class Program
    {
        // Preview <film.json> <out dir>: one .bin per shape item, and an index
        static void Main(string[] a)
        {
            var doc = JsonDocument.Parse(File.ReadAllText(a[0])).RootElement; Directory.CreateDirectory(a[1]); var index = new Dictionary<string, object>();
            foreach (var set in doc.GetProperty("sets").EnumerateObject())
            {
                int n = 0; foreach (var i in set.Value.GetProperty("items").EnumerateArray())
                {
                    n++; if (!i.TryGetProperty("shape", out var sh)) continue; var id = i.TryGetProperty("id", out var d) ? d.GetString() : "i" + n; Kit.Out.Clear(); var root = new GameObject("root").transform;
                    if (!i.TryGetProperty("seed", out _)) { } Shapes.Build(sh.GetString(), root, (k, v) => i.TryGetProperty(k, out var x) ? x.GetSingle() : k == "seed" ? n : v, (k, v) => i.TryGetProperty(k, out var x) ? x.GetString() : v);
                    var parts = new List<object>(); var file = $"{set.Name}.{id}.bin"; using var w = new BinaryWriter(File.Create(Path.Combine(a[1], file)));
                    foreach (var (name, m, mat, at) in Kit.Out)
                    {
                        var off = new Vector3(0, 0, 0); for (var t = at; t != null; t = t.parent) off += t.localPosition; parts.Add(new { name, mat, v = m.vertices.Length, t = m.tris.Length });
                        foreach (var v in m.vertices) { w.Write(v.x + off.x); w.Write(v.y + off.y); w.Write(v.z + off.z); } foreach (var u in m.uv) { w.Write(u.x); w.Write(u.y); } foreach (var t in m.tris) w.Write(t);
                    }

                    index[$"{set.Name}.{id}"] = new { file, parts };
                }
            }

            File.WriteAllText(Path.Combine(a[1], "index.json"), JsonSerializer.Serialize(index)); Console.WriteLine(index.Count + " shapes");
        }
    }
}
