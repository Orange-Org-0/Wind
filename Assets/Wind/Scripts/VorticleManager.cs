using System.Collections.Generic;
using UnityEngine;
using UnityEngine.VFX;

public class VorticleManager : MonoBehaviour
{
    [System.Serializable]
    struct Vorticle
    {
        public Vector3 position;
        public float size;
        public Vector4 strength;
        public Vector3 Axis;
        public int sourceID;
        Vorticle (Vector3 position, float size, Vector4 strength, Vector3 Axis, int sourceID)
        {
            this.position = position;
            this.size = size;
            this.strength = strength;
            this.Axis = Axis;
            this.sourceID = sourceID;
        }
    }

    public VisualEffect vorticleEmitter;
   
    [SerializeField] Vorticle vorticle = new Vorticle();

    [SerializeField] List<int> killSourceIDs = new List<int>();
    GraphicsBuffer killBuffer;

    public void SpawnVorticle()
    {
        using var data = vorticleEmitter.CreateVFXEventAttribute();
        data.SetVector3("position", vorticle.position);
        data.SetFloat("size", vorticle.size);
        if (data.HasVector4("Strength"))
            data.SetVector4("Strength", vorticle.strength);
        if (data.HasVector3("Axis"))
            data.SetVector3("Axis", vorticle.Axis);
        if (data.HasInt("SourceID"))
            data.SetInt("SourceID", vorticle.sourceID);
        vorticleEmitter.SendEvent("EmitVorticle", data);
    }

    public void KillVorticle()
    {
        if (!vorticleEmitter || !vorticleEmitter.isActiveAndEnabled || vorticleEmitter.pause)
            return;

        int count = killSourceIDs.Count;
        if (killBuffer == null || count > killBuffer.count)
        {
            killBuffer?.Release();
            int capacity = Mathf.NextPowerOfTwo(Mathf.Max(1, count));
            killBuffer = new GraphicsBuffer(GraphicsBuffer.Target.Structured, capacity, sizeof(int));
            vorticleEmitter.SetGraphicsBuffer("KillSourceIDs", killBuffer);
        }

        if (count > 0)
            killBuffer.SetData(killSourceIDs);

        vorticleEmitter.SetInt("KillCount", count);
        killSourceIDs.Clear();
    }

    public void RequestKill(int killSourceID)
    {
        killSourceIDs.Add(killSourceID);
    }

    void LateUpdate()
    {
        KillVorticle();
    }

    void OnDisable()
    {
        if (vorticleEmitter && killBuffer != null)
        {
            vorticleEmitter.SetInt("KillCount", 0);
            vorticleEmitter.ResetOverride("KillSourceIDs");
        }

        killBuffer?.Release();
        killBuffer = null;
        killSourceIDs.Clear();
    }
}
