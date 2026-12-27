using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DoW4Film
{
    /// <summary>Collects flat-shaded polygons and turns them into a mesh.</summary>
    internal sealed class MB
    {
        readonly List<Vector3> _p = new List<Vector3>(), _n = new List<Vector3>();
        readonly List<Vector2> _u = new List<Vector2>();
        readonly List<int> _i = new List<int>();
        public float Uvs = .25f;
        public Matrix4x4 M = Matrix4x4.identity;
        public bool Empty => _p.Count == 0;

        public void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector2[] uv = null)
        {
            a = M.MultiplyPoint3x4(a); b = M.MultiplyPoint3x4(b); c = M.MultiplyPoint3x4(c); d = M.MultiplyPoint3x4(d);
            var n = Vector3.Cross(b - a, c - a);
            if (n.sqrMagnitude < 1e-10f) n = Vector3.Cross(c - a, d - a);
            if (n.sqrMagnitude < 1e-10f) return;
            n.Normalize();
            int k = _p.Count;
            _p.Add(a); _p.Add(b); _p.Add(c); _p.Add(d);
            for (int i = 0; i < 4; i++) _n.Add(n);
            if (uv != null) _u.AddRange(uv);
            else
            {
                // flat mapping along the dominant axes, so stone keeps its scale on every face
                Vector3 t = Mathf.Abs(n.y) > .7f ? Vector3.right : Vector3.Cross(Vector3.up, n).normalized, s = Vector3.Cross(n, t);
                foreach (var q in new[] { a, b, c, d }) _u.Add(new Vector2(Vector3.Dot(q, t), Vector3.Dot(q, s)) * Uvs);
            }

            _i.Add(k); _i.Add(k + 1); _i.Add(k + 2); _i.Add(k); _i.Add(k + 2); _i.Add(k + 3);
        }

        public void Quad2(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector2[] uv = null)
        {
            Quad(a, b, c, d, uv);
            Quad(d, c, b, a, uv == null ? null : new[] { uv[3], uv[2], uv[1], uv[0] });
        }

        public void Box(Vector3 lo, Vector3 hi)
        {
            Vector3 V(int x, int y, int z) => new Vector3(x == 0 ? lo.x : hi.x, y == 0 ? lo.y : hi.y, z == 0 ? lo.z : hi.z);
            Quad(V(0, 0, 0), V(0, 1, 0), V(1, 1, 0), V(1, 0, 0)); Quad(V(1, 0, 1), V(1, 1, 1), V(0, 1, 1), V(0, 0, 1));
            Quad(V(0, 0, 1), V(0, 1, 1), V(0, 1, 0), V(0, 0, 0)); Quad(V(1, 0, 0), V(1, 1, 0), V(1, 1, 1), V(1, 0, 1));
            Quad(V(0, 1, 0), V(0, 1, 1), V(1, 1, 1), V(1, 1, 0)); Quad(V(0, 0, 1), V(0, 0, 0), V(1, 0, 0), V(1, 0, 1));
        }

        public void Block(Vector3 mid, Vector3 size) => Box(mid - size * .5f, mid + size * .5f);

        /// <summary>A square beam between two points.</summary>
        public void Beam(Vector3 a, Vector3 b, float w)
        {
            var d = (b - a).normalized;
            var s = Vector3.Cross(Mathf.Abs(d.y) > .9f ? Vector3.right : Vector3.up, d).normalized * w * .5f;
            var u = Vector3.Cross(d, s).normalized * w * .5f;
            Vector3[] A = { a - s - u, a + s - u, a + s + u, a - s + u }, B = { b - s - u, b + s - u, b + s + u, b - s + u };
            for (int i = 0; i < 4; i++) { int j = (i + 1) % 4; Quad(A[i], A[j], B[j], B[i]); }
            Quad(A[3], A[2], A[1], A[0]); Quad(B[0], B[1], B[2], B[3]);
        }

        /// <summary>A prism between two outlines (same point count, counter-clockwise seen from above).</summary>
        public void Loft(Vector3[] lo, Vector3[] hi) { for (int i = 0; i < lo.Length; i++) { int j = (i + 1) % lo.Length; Quad(lo[j], lo[i], hi[i], hi[j]); } }

        public void Cap(Vector3[] r, bool up = true)
        {
            for (int i = 1; i + 1 < r.Length; i += 2)
            {
                var d = r[Math.Min(i + 2, r.Length - 1)];
                if (up) Quad(r[0], d, r[i + 1], r[i]); else Quad(r[0], r[i], r[i + 1], d);
            }
        }

        /// <summary>Turned on a lathe: profile = radius, height, radius, height ...</summary>
        public void Lathe(int sides, params float[] prof)
        {
            Vector3[] last = null;
            for (int i = 0; i + 1 < prof.Length; i += 2)
            {
                var r = Poly(sides, Mathf.Max(.001f, prof[i]), prof[i + 1]);
                if (last != null) Loft(last, r);
                last = r;
            }

            Cap(last);
        }

        public Mesh Build(string name)
        {
            var m = new Mesh { name = "film_" + name };
            if (_p.Count > 65000) m.indexFormat = IndexFormat.UInt32;
            m.vertices = _p.ToArray(); m.normals = _n.ToArray(); m.uv = _u.ToArray();
            m.SetTriangles(_i.ToArray(), 0);
            m.RecalculateBounds(); m.RecalculateTangents();
            m.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return m;
        }

        public static Vector3[] Poly(int n, float r, float y, float turn = 0f, float sx = 1f, float sz = 1f)
        {
            var a = new Vector3[n];
            for (int i = 0; i < n; i++) { float t = turn - i * Mathf.PI * 2 / n; a[i] = new Vector3(Mathf.Cos(t) * r * sx, y, Mathf.Sin(t) * r * sz); }
            Array.Reverse(a);
            return a;
        }
    }
}
