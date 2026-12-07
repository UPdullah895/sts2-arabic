using System;
using System.Collections.Generic;
using System.Text.Json;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Modding;

namespace ArabicCardToggle;

[ModInitializer("Initialize")]
public static class ToggleMod
{
    private const string LogTag = "[ArabicCardToggle] ";

    internal static Dictionary<string, string> Ar;
    internal static Dictionary<string, string> En;
    internal static bool ShowEn;
    internal static bool Armed;

    private static bool _held;
    private static bool _dumpHeld;
    private static bool _autoDumped;
    private static int _frameCount;
    private static bool _bound;

    public static void Initialize()
    {
        try
        {
            Ar = LoadJson("res://ArabicCardToggle/data/ar.json");
            En = LoadJson("res://ArabicCardToggle/data/en.json");
        }
        catch (Exception e)
        {
            GD.PrintErr(LogTag + "failed to load data: " + e);
            return;
        }

        try { new Harmony("ArabicCardToggle").PatchAll(typeof(ToggleMod).Assembly); }
        catch (Exception e) { GD.PrintErr(LogTag + "harmony: " + e.Message); }

        GD.Print(LogTag + $"loaded ar={Ar.Count} en={En.Count}");
        TryBind();
    }

    private static Dictionary<string, string> LoadJson(string path)
    {
        using var f = FileAccess.Open(path, FileAccess.ModeFlags.Read);
        if (f == null)
            throw new Exception("cannot open " + path);
        var txt = f.GetAsText();
        return JsonSerializer.Deserialize<Dictionary<string, string>>(txt)
               ?? throw new Exception("empty json " + path);
    }

    private static void TryBind()
    {
        if (_bound) return;
        if (Engine.GetMainLoop() is SceneTree tree)
        {
            tree.ProcessFrame += OnFrame;
            _bound = true;
            GD.Print(LogTag + "bound to process_frame");
        }
    }

    private static void OnFrame()
    {
        if (!_bound) { TryBind(); return; }
        bool down = Input.IsPhysicalKeyPressed(Key.F8);
        _frameCount++;
        if (!_autoDumped && _frameCount > 300 && LocManager.Instance != null
            && LocManager.Instance.Language == "ara")
        { _autoDumped = true; CardLibraryHook.Dump(); }
        if (down && !_held)
        {
            _held = true;
            Toggle();
        }
        else if (!down)
        {
            _held = false;
        }
    }

    private static void Toggle()
    {
        if (Ar == null || En == null) return;
        var mgr = LocManager.Instance;
        if (mgr == null) { GD.PrintErr(LogTag + "no LocManager"); return; }

        ShowEn = !ShowEn;
        Armed = true;

        CardLibraryHook.Refresh();

        GD.Print(LogTag + $"cards -> {(ShowEn ? "EN" : "AR")} (lang={mgr.Language})");
    }
}

/// <summary>Remembers the open card library so a toggle can rebuild its grid immediately.</summary>
public static class CardLibraryHook
{
    private static Node _instance;

    public static void Remember(Node lib) => _instance = lib;

    /// <summary>F9 — dump what the merged cards table really contains for a few keys.</summary>
    public static void Dump()
    {
        try
        {
            var mgr = LocManager.Instance;
            if (mgr == null) return;
            var t = mgr.GetTable("cards");
            Godot.GD.Print("[ArabicCardToggle] lang=" + mgr.Language);
            foreach (var k in new[] { "ZAP.description", "BALL_LIGHTNING.description", "HOLOGRAM.description", "CHILL.description" })
                Godot.GD.Print("[ArabicCardToggle] " + k + " => " + t.GetRawText(k));
            var keys = new System.Collections.Generic.List<string>(t.Keys);
            int zap = 0;
            foreach (var k in keys) if (k.StartsWith("ZAP")) { zap++; if (zap < 4) Godot.GD.Print("[ArabicCardToggle] key " + k); }
            Godot.GD.Print("[ArabicCardToggle] table keys=" + keys.Count);
        }
        catch (Exception e) { Godot.GD.PrintErr("[ArabicCardToggle] dump failed: " + e.Message); }
    }

    public static void Refresh()
    {
        if (_instance == null || !GodotObject.IsInstanceValid(_instance)) return;
        try
        {
            var m = _instance.GetType().GetMethod("UpdateFilter",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic |
                System.Reflection.BindingFlags.Public);
            m?.Invoke(_instance, new object[] { false });
            Godot.GD.Print("[ArabicCardToggle] grid refreshed");
        }
        catch (Exception e)
        {
            Godot.GD.PrintErr("[ArabicCardToggle] refresh failed: " + e.Message);
        }
    }
}

[HarmonyPatch(typeof(MegaCrit.Sts2.Core.Nodes.Screens.CardLibrary.NCardLibrary), "_Ready")]
public static class CardLibraryReadyPatch
{
    public static void Postfix(MegaCrit.Sts2.Core.Nodes.Screens.CardLibrary.NCardLibrary __instance)
        => CardLibraryHook.Remember(__instance);
}

/// <summary>Serves English card text while the toggle is on, Arabic when off.</summary>
[HarmonyPatch(typeof(LocTable), nameof(LocTable.GetRawText))]
public static class LocTableRawTextPatch
{
    public static void Postfix(string key, LocTable __instance, ref string __result)
    {
        if (!ToggleMod.Armed || ToggleMod.Ar == null || ToggleMod.En == null) return;
        var mgr = LocManager.Instance;
        if (mgr == null) return;
        if (!ReferenceEquals(__instance, mgr.GetTable("cards"))) return;

        var dict = ToggleMod.ShowEn ? ToggleMod.En : ToggleMod.Ar;
        if (dict.TryGetValue(key, out var text))
            __result = text;
    }
}
