using System.Collections.Generic;
using Unity.Collections.LowLevel.Unsafe;
using UnityEngine;
using UnityEngine.VFX;

[DisallowMultipleComponent]
public class VorticleManager : MonoBehaviour
{
    public static VorticleManager Active { get; private set; }

    const int VorticleCapacity = 16;

    [System.Serializable]
    [VFXType(VFXTypeAttribute.Usage.GraphicsBuffer)]
    public struct Vorticle
    {
        public Vector3 position;
        public float size;
        public Vector4 strength;
        public Vector3 Axis;
        public int sourceID;
    }

    [SerializeField] ComputeShader vorticleCompute;
    [SerializeField] VisualEffect visualizer;
    public Vorticle vorticle;
    public List<int> killSourceIDs = new List<int>();
    readonly List<int> killRequests = new List<int>(VorticleCapacity);
    readonly List<Vorticle> spawnRequests = new List<Vorticle>(VorticleCapacity);

    public GraphicsBuffer VorticleBuffer { get; private set; }
    public GraphicsBuffer AliveCount { get; private set; }
    GraphicsBuffer spawnBuffer;
    GraphicsBuffer killBuffer;
    int updateKernel;

    void OnEnable()
    {
        if (Active && Active != this)
        {
            Debug.LogWarning("Multiple VorticleManagers are active. Disabling the new one.", this);
            enabled = false;
            return;
        }

        if (!vorticleCompute || !vorticleCompute.HasKernel("UpdateVorticles"))
        {
            Debug.LogError("Assign Vorticle.compute with the UpdateVorticles kernel.", this);
            enabled = false;
            return;
        }

        updateKernel = vorticleCompute.FindKernel("UpdateVorticles");
        int stride = UnsafeUtility.SizeOf<Vorticle>();
        VorticleBuffer = new GraphicsBuffer(GraphicsBuffer.Target.Structured, VorticleCapacity, stride);
        AliveCount = new GraphicsBuffer(GraphicsBuffer.Target.Structured, 1, sizeof(uint));
        AliveCount.SetData(new uint[] { 0 });
        spawnBuffer = new GraphicsBuffer(GraphicsBuffer.Target.Structured, VorticleCapacity, stride);
        killBuffer = new GraphicsBuffer(GraphicsBuffer.Target.Structured, VorticleCapacity, sizeof(int));

        vorticleCompute.SetBuffer(updateKernel, "VorticleBuffer", VorticleBuffer);
        vorticleCompute.SetBuffer(updateKernel, "AliveCount", AliveCount);
        vorticleCompute.SetBuffer(updateKernel, "SpawnBuffer", spawnBuffer);
        vorticleCompute.SetBuffer(updateKernel, "KillSourceIDs", killBuffer);
        vorticleCompute.SetInt("Capacity", VorticleCapacity);

        Shader.SetGlobalBuffer("_VorticleBuffer", VorticleBuffer);
        Shader.SetGlobalBuffer("_AliveCount", AliveCount);
        if (visualizer)
        {
            visualizer.SetGraphicsBuffer("VorticleBuffer", VorticleBuffer);
            visualizer.SetGraphicsBuffer("AliveCount", AliveCount);
        }

        Active = this;
    }

    public void RequestSpawn(Vorticle value)
    {
        if (spawnRequests.Count < VorticleCapacity)
            spawnRequests.Add(value);
    }

    public void RequestKill(int sourceID)
    {
        if (killRequests.Contains(sourceID))
            return;

        if (killRequests.Count >= VorticleCapacity)
        {
            Debug.LogWarning($"Kill request limit ({VorticleCapacity}) reached. Ignoring sourceID {sourceID}.", this);
            return;
        }

        killRequests.Add(sourceID);
    }

    void LateUpdate()
    {
        UpdateVorticles();
    }

    void UpdateVorticles()
    {
        int spawnCount = spawnRequests.Count;
        if (Active != this || (spawnCount == 0 && killRequests.Count == 0))
            return;

        if (spawnCount > 0)
            spawnBuffer.SetData(spawnRequests);

        if (killRequests.Count > 0)
            killBuffer.SetData(killRequests);

        vorticleCompute.SetInt("KillGroupCount", killRequests.Count);
        vorticleCompute.SetInt("SpawnCount", spawnCount);
        vorticleCompute.Dispatch(updateKernel, 1, 1, 1);

        killRequests.Clear();
        spawnRequests.Clear();
    }

    void OnDisable()
    {
        if (Active != this)
            return;

        Shader.SetGlobalBuffer("_VorticleBuffer", (GraphicsBuffer)null);
        Shader.SetGlobalBuffer("_AliveCount", (GraphicsBuffer)null);
        if (visualizer)
        {
            visualizer.ResetOverride("VorticleBuffer");
            visualizer.ResetOverride("AliveCount");
        }

        VorticleBuffer.Release();
        AliveCount.Release();
        spawnBuffer.Release();
        killBuffer.Release();
        VorticleBuffer = null;
        AliveCount = null;
        killRequests.Clear();
        spawnRequests.Clear();
        Active = null;
    }
}
