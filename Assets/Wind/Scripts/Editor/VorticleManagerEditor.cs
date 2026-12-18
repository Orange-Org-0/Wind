using UnityEditor;
using UnityEngine;

[CustomEditor(typeof(VorticleManager))]
public class VorticleManagerEditor : Editor
{
    public override void OnInspectorGUI()
    {
        DrawDefaultInspector();

        var manager = (VorticleManager)target;
        var emitter = manager.vorticleEmitter;
        using (new EditorGUI.DisabledScope(!emitter || !emitter.visualEffectAsset))
        {
            if (GUILayout.Button("Spawn Vorticle"))
                manager.SpawnVorticle();

            if (GUILayout.Button("Kill Vorticle"))
                manager.KillVorticle();
        }
    }
}
