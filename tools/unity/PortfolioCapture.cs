// Portfolio screenshot capture for Unity projects.
// Drop this file into  Assets/Editor/  of any Unity project, then either:
//   • menu:  Tools > Portfolio Capture > Capture Play Session
//   • command line:
//       Unity.exe -projectPath "<project>" -executeMethod PortfolioCapture.RunFromCommandLine
//                 -captureScene "Assets/Scenes/MainLevel.unity" -captureCount 6 -captureInterval 2.5
// It enters Play Mode in the given scene (or the open/first build scene), lets the game run,
// and saves 1920x1080 PNGs from the active camera to  <project>/PortfolioCaptures/ .
// With -quitAfter (command-line default) the editor closes when done.
#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

[InitializeOnLoad]
public static class PortfolioCapture
{
    const string K = "PortfolioCapture.";
    const int W = 1920, H = 1080;

    static PortfolioCapture()
    {
        EditorApplication.playModeStateChanged += s =>
        {
            if (s == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(K + "active", false))
                new GameObject("~PortfolioCapture").AddComponent<Runner>();
            if (s == PlayModeStateChange.EnteredEditMode && SessionState.GetBool(K + "done", false))
            {
                SessionState.SetBool(K + "active", false); SessionState.SetBool(K + "done", false);
                Debug.Log("[PortfolioCapture] finished → " + OutDir());
                if (SessionState.GetBool(K + "quit", false)) EditorApplication.Exit(0);
            }
        };
    }

    [MenuItem("Tools/Portfolio Capture/Capture Play Session")]
    public static void CaptureMenu() => Start(null, 6, 2.5f, 3f, false);

    public static void RunFromCommandLine()
    {
        string[] a = Environment.GetCommandLineArgs();
        string Arg(string n, string d) { int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : d; }
        Start(Arg("-captureScene", null),
              int.Parse(Arg("-captureCount", "6")),
              float.Parse(Arg("-captureInterval", "2.5"), System.Globalization.CultureInfo.InvariantCulture),
              float.Parse(Arg("-captureDelay", "3"), System.Globalization.CultureInfo.InvariantCulture),
              Array.IndexOf(a, "-noQuit") < 0);
    }

    static void Start(string scene, int count, float interval, float delay, bool quit)
    {
        if (!string.IsNullOrEmpty(scene)) EditorSceneManager.OpenScene(scene);
        else if (EditorBuildSettings.scenes.Length > 0 && string.IsNullOrEmpty(EditorSceneManager.GetActiveScene().path))
            EditorSceneManager.OpenScene(EditorBuildSettings.scenes[0].path);
        SessionState.SetBool(K + "active", true);
        SessionState.SetBool(K + "quit", quit);
        SessionState.SetInt(K + "count", count);
        SessionState.SetFloat(K + "interval", interval);
        SessionState.SetFloat(K + "delay", delay);
        SessionState.SetString(K + "scene", Path.GetFileNameWithoutExtension(EditorSceneManager.GetActiveScene().path));
        Directory.CreateDirectory(OutDir());
        EditorApplication.EnterPlaymode();
    }

    static string OutDir() => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "PortfolioCaptures"));

    class Runner : MonoBehaviour
    {
        float next; int taken;
        void Start() { DontDestroyOnLoad(gameObject); next = Time.realtimeSinceStartup + SessionState.GetFloat(K + "delay", 3); }
        void LateUpdate()
        {
            if (Time.realtimeSinceStartup < next) return;
            Capture(taken + 1);
            taken++;
            next = Time.realtimeSinceStartup + SessionState.GetFloat(K + "interval", 2.5f);
            if (taken >= SessionState.GetInt(K + "count", 6))
            {
                SessionState.SetBool(K + "done", true);
                EditorApplication.ExitPlaymode();
            }
        }

        static void Capture(int n)
        {
            var cams = Camera.allCameras;
            Array.Sort(cams, (x, y) => x.depth.CompareTo(y.depth));
            if (cams.Length == 0) { Debug.LogWarning("[PortfolioCapture] no active camera"); return; }
            var rt = RenderTexture.GetTemporary(W, H, 24, RenderTextureFormat.ARGB32);
            rt.antiAliasing = 8;
            foreach (var c in cams)              // render the whole camera stack in depth order
            {
                var prev = c.targetTexture; c.targetTexture = rt; c.Render(); c.targetTexture = prev;
            }
            var prevActive = RenderTexture.active; RenderTexture.active = rt;
            var tex = new Texture2D(W, H, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply();
            RenderTexture.active = prevActive; RenderTexture.ReleaseTemporary(rt);
            string file = Path.Combine(OutDir(), $"{SessionState.GetString(K + "scene", "scene")}_{n:00}.png");
            File.WriteAllBytes(file, tex.EncodeToPNG());
            UnityEngine.Object.Destroy(tex);
            Debug.Log("[PortfolioCapture] saved " + file);
        }
    }
}
#endif
