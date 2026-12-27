// Just enough of Unity's maths and scene types to run film/Shapes.cs outside the game.
using System;
using System.Collections.Generic;

namespace UnityEngine.Rendering { public enum IndexFormat { UInt16, UInt32 } }

namespace UnityEngine
{
    public struct Vector2 { public float x, y; public Vector2(float a, float b) { x = a; y = b; } public static Vector2 operator *(Vector2 a, float b) => new Vector2(a.x * b, a.y * b); }
    public struct Color { public float r, g, b, a; public Color(float r, float g, float b, float a = 1) { this.r = r; this.g = g; this.b = b; this.a = a; } public static Color white => new Color(1, 1, 1); }

    public struct Vector3
    {
        public float x, y, z; public Vector3(float a, float b, float c) { x = a; y = b; z = c; }
        public static Vector3 up => new Vector3(0, 1, 0); public static Vector3 right => new Vector3(1, 0, 0); public static Vector3 forward => new Vector3(0, 0, 1); public static Vector3 back => new Vector3(0, 0, -1); public static Vector3 zero => new Vector3(0, 0, 0); public static Vector3 one => new Vector3(1, 1, 1);
        public static Vector3 operator +(Vector3 a, Vector3 b) => new Vector3(a.x + b.x, a.y + b.y, a.z + b.z); public static Vector3 operator -(Vector3 a, Vector3 b) => new Vector3(a.x - b.x, a.y - b.y, a.z - b.z); public static Vector3 operator -(Vector3 a) => new Vector3(-a.x, -a.y, -a.z);
        public static Vector3 operator *(Vector3 a, float b) => new Vector3(a.x * b, a.y * b, a.z * b); public static Vector3 operator *(float b, Vector3 a) => a * b; public static Vector3 operator /(Vector3 a, float b) => a * (1 / b);
        public float sqrMagnitude => x * x + y * y + z * z; public float magnitude => MathF.Sqrt(sqrMagnitude); public Vector3 normalized { get { var m = magnitude; return m > 1e-5f ? this / m : zero; } } public void Normalize() { this = normalized; }
        public static float Dot(Vector3 a, Vector3 b) => a.x * b.x + a.y * b.y + a.z * b.z; public static Vector3 Cross(Vector3 a, Vector3 b) => new Vector3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
    }

    public struct Quaternion
    {
        public float x, y, z, w; public static Quaternion identity => new Quaternion { w = 1 };
        public static Quaternion operator *(Quaternion a, Quaternion b) => new Quaternion { x = a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y = a.w * b.y + a.y * b.w + a.z * b.x - a.x * b.z, z = a.w * b.z + a.z * b.w + a.x * b.y - a.y * b.x, w = a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z };
        static Quaternion Axis(float d, float ax, float ay, float az) { float h = d * MathF.PI / 360, s = MathF.Sin(h); return new Quaternion { x = ax * s, y = ay * s, z = az * s, w = MathF.Cos(h) }; }
        public static Quaternion Euler(float a, float b, float c) => Axis(b, 0, 1, 0) * Axis(a, 1, 0, 0) * Axis(c, 0, 0, 1); // Unity: z, then x, then y
        public static Vector3 operator *(Quaternion q, Vector3 v) { var u = new Vector3(q.x, q.y, q.z); var t = 2 * Vector3.Cross(u, v); return v + q.w * t + Vector3.Cross(u, t); }
    }

    public struct Matrix4x4
    {
        Vector3 _x, _y, _z, _t; public static Matrix4x4 identity => new Matrix4x4 { _x = Vector3.right, _y = Vector3.up, _z = Vector3.forward };
        public static Matrix4x4 TRS(Vector3 t, Quaternion r, Vector3 s) => new Matrix4x4 { _x = r * Vector3.right * s.x, _y = r * Vector3.up * s.y, _z = r * Vector3.forward * s.z, _t = t };
        public static Matrix4x4 Translate(Vector3 t) => TRS(t, Quaternion.identity, Vector3.one); public static Matrix4x4 Rotate(Quaternion q) => TRS(Vector3.zero, q, Vector3.one);
        Vector3 Dir(Vector3 p) => _x * p.x + _y * p.y + _z * p.z; public Vector3 MultiplyPoint3x4(Vector3 p) => Dir(p) + _t;
        public static Matrix4x4 operator *(Matrix4x4 a, Matrix4x4 b) => new Matrix4x4 { _x = a.Dir(b._x), _y = a.Dir(b._y), _z = a.Dir(b._z), _t = a.MultiplyPoint3x4(b._t) };
    }

    public static class Mathf
    {
        public const float PI = MathF.PI, Deg2Rad = PI / 180; public static float Sin(float a) => MathF.Sin(a); public static float Cos(float a) => MathF.Cos(a); public static float Sqrt(float a) => MathF.Sqrt(a); public static float Abs(float a) => MathF.Abs(a); public static float Floor(float a) => MathF.Floor(a);
        public static float Min(params float[] v) { var m = v[0]; foreach (var x in v) m = MathF.Min(m, x); return m; } public static float DeltaAngle(float a, float b) { var d = (b - a) % 360; return d > 180 ? d - 360 : d < -180 ? d + 360 : d; } public static float Max(float a, float b) => MathF.Max(a, b); public static int Max(int a, int b) => Math.Max(a, b); public static float Clamp01(float a) => MathF.Min(1, MathF.Max(0, a)); public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t);
    }

    public enum HideFlags { DontUnloadUnusedAsset }
    public class Object { public string name; public HideFlags hideFlags; }
    public class Mesh : Object { public Rendering.IndexFormat indexFormat; public Vector3[] vertices, normals; public Vector2[] uv; public int[] tris; public void SetTriangles(int[] t, int s) { tris = t; } public void RecalculateBounds() { } public void RecalculateTangents() { } }
    public class Material : Object { }
    public class GameObject : Object { public Transform transform; public GameObject(string n) { name = n; transform = new Transform { gameObject = this }; } }
    public class Transform : Object { public GameObject gameObject; public Transform parent; public Vector3 localPosition; public void SetParent(Transform p, bool w) { parent = p; } }
}
