using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

[InitializeOnLoad]
internal static class VegetationWindPreview
{
    static VegetationController[] controllers = Array.Empty<VegetationController>();
    static WindManager[] managers = Array.Empty<WindManager>();
    static readonly Dictionary<VegetationController, Preview> previews = new();
    static bool refresh = true;
    static double lastUpdate;

    static VegetationWindPreview()
    {
        EditorApplication.update += Update;
        EditorApplication.hierarchyChanged += Refresh;
        EditorApplication.projectChanged += Reset;
        EditorApplication.playModeStateChanged += state =>
        {
            if (state == PlayModeStateChange.ExitingEditMode || state == PlayModeStateChange.EnteredEditMode)
                Reset();
        };
        AssemblyReloadEvents.beforeAssemblyReload += Reset;
        EditorApplication.quitting += Reset;
    }

    static void Refresh() => refresh = true;

    static void Reset()
    {
        foreach (var preview in previews.Values)
            preview.Restore();
        previews.Clear();
        lastUpdate = 0;
        Refresh();
    }

    static void Update()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling)
            return;

        double now = EditorApplication.timeSinceStartup;
        double elapsed = now - lastUpdate;
        if (elapsed < 1.0 / 60.0)
            return;
        float dt = lastUpdate == 0 ? 0f : Mathf.Min((float)elapsed, 1f / 20f);
        lastUpdate = now;

        if (refresh)
        {
            controllers = Object.FindObjectsByType<VegetationController>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            managers = Object.FindObjectsByType<WindManager>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            foreach (var previous in new List<VegetationController>(previews.Keys))
                if (Array.IndexOf(controllers, previous) < 0 || !previous)
                    Stop(previous);
            refresh = false;
        }

        var mainStage = StageUtility.GetMainStageHandle();
        foreach (var controller in controllers)
        {
            if (!controller) continue;
            var wind = controller.windManager;
            if (!wind)
                foreach (var candidate in managers)
                    if (candidate && candidate.isActiveAndEnabled && mainStage.Contains(candidate.gameObject))
                    {
                        wind = candidate;
                        break;
                    }

            if (!controller.isActiveAndEnabled || !controller.modelJson || !wind || !wind.isActiveAndEnabled
                || !mainStage.Contains(controller.gameObject) || !controller.TryGetComponent<Renderer>(out var renderer))
            {
                Stop(controller);
                continue;
            }

            if (!previews.TryGetValue(controller, out var preview) || preview.Renderer != renderer)
            {
                preview?.Restore();
                previews[controller] = preview = new Preview(renderer);
            }
            preview.Tick(controller, wind, dt);
        }
        if (previews.Count > 0)
            SceneView.RepaintAll();
    }

    static void Stop(VegetationController controller)
    {
        if (previews.Remove(controller, out var preview))
            preview.Restore();
    }

    sealed class Preview
    {
        public readonly Renderer Renderer;
        readonly SpringValue trunk = new(0, 0), branch = new(0, 0);
        readonly Vector4[] history = new Vector4[22];
        readonly MaterialPropertyBlock original = new(), block = new();
        readonly Dictionary<int, MaterialPropertyBlock> originalSlots = new();
        TextAsset boundsAsset;
        VegetationController.ModelData bounds;
        float time;

        public Preview(Renderer renderer)
        {
            Renderer = renderer;
            renderer.GetPropertyBlock(original);
            // Per-slot overrides take precedence over a renderer-wide block.
            var slots = renderer.sharedMaterials;
            for (int i = 0; i < slots.Length; i++)
            {
                renderer.GetPropertyBlock(block, i);
                if (block.isEmpty) continue;
                var saved = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(saved, i);
                originalSlots.Add(i, saved);
            }
        }

        public void Tick(VegetationController c, WindManager wind, float dt)
        {
            if (boundsAsset != c.modelJson)
            {
                boundsAsset = c.modelJson;
                bounds = JsonUtility.FromJson<VegetationController.ModelData>(boundsAsset.text);
            }

            time += dt;
            Vector3 direction = wind.WindDirection;
            Array.Copy(history, 0, history, 1, history.Length - 1);
            history[0] = new Vector4(direction.x, direction.y, direction.z, wind.WindStrength);
            float delay = Mathf.Clamp(c.FrameDelay, 0f, history.Length - 2);
            int frame = Mathf.FloorToInt(delay);
            Vector4 delayed = Vector4.Lerp(history[frame], history[frame + 1], delay - frame);

            trunk.UpdateParams(c.BendFrequency, c.BendDampingRatio);
            branch.UpdateParams(c.BendFrequency, c.BendDampingRatio);
            trunk.value += wind.WindStrength * dt;
            branch.value += delayed.w * dt;
            Vector3 noiseAt = c.transform.position * c.TrunkNoiseScale + direction * (time * c.TrunkNoiseSpeed);
            float noise = Mathf.Clamp01(Mathf.PerlinNoise(noiseAt.x, noiseAt.z));
            float trunkStrength = trunk.UpdateValue(dt) * (1f + 0.2f * noise);
            float branchStrength = branch.UpdateValue(dt);

            void WriteWind()
            {
                block.SetVector("_HWBakeMin", bounds.bakeMin);
                block.SetVector("_HWBakeSize", bounds.bakeSize);
                block.SetVector("_TrunkBendDirection", direction);
                block.SetFloat("_TrunkBendStrength", trunkStrength);
                block.SetVector("_BranchBendDirection", (Vector3)delayed);
                block.SetFloat("_BranchBendStrength", branchStrength);
            }

            Renderer.GetPropertyBlock(block);
            WriteWind();
            Renderer.SetPropertyBlock(block);
            foreach (int slot in originalSlots.Keys)
            {
                Renderer.GetPropertyBlock(block, slot);
                WriteWind();
                Renderer.SetPropertyBlock(block, slot);
            }
        }

        public void Restore()
        {
            if (!Renderer) return;
            Renderer.SetPropertyBlock(original.isEmpty ? null : original);
            int slots = Renderer.sharedMaterials.Length;
            foreach (var pair in originalSlots)
                if (pair.Key < slots) Renderer.SetPropertyBlock(pair.Value, pair.Key);
        }
    }
}

