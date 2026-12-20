using UnityEditor;
using UnityEngine;

[CustomEditor(typeof(VorticleManager))]
public class VorticleManagerEditor : Editor
{
    public override void OnInspectorGUI()
    {
        DrawDefaultInspector();

        var manager = (VorticleManager)target;
        using (new EditorGUI.DisabledScope(VorticleManager.Active != manager))
        {
            if (GUILayout.Button("Spawn Vorticle"))
                manager.RequestSpawn(manager.vorticle);

            if (GUILayout.Button("Kill Vorticle"))
            {
                foreach (int sourceID in manager.killSourceIDs)
                    manager.RequestKill(sourceID);
            }
        }
    }
}
