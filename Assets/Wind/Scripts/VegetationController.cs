using UnityEngine;
using UnityEngine.Serialization;

public class VegetationController : MonoBehaviour, ISerializationCallbackReceiver
{
    [HideInInspector] public SpringValue BendValue;
    [HideInInspector] public SpringValue BranchBendValue;
    public WindManager windManager;
    [FormerlySerializedAs("BendFrequency")] public float TrunkFreq = 1f;
    [FormerlySerializedAs("BendDampingRatio")] public float TrunkDamp = 0.5f;
    public float BranchFreq = 1f;
    public float BranchDamp = 0.5f;
    [SerializeField, HideInInspector] private bool hasSeparateSprings;
    [Min(0f)] public float TrunkNoiseScale = 1f;
    [Min(0f)] public float TrunkNoiseSpeed = 1f;
    private Material[] materials;
    private Vector4[] WindHistory;
    public TextAsset modelJson;

    [System.Serializable]
    public class ModelData
    {
        public Vector3 bakeMin;
        public Vector3 bakeSize;
    }
    [Range(0.0f, 20f)] public float FrameDelay = 0.0f;

    private Vector3 TrunkWindDirection;
    private float TrunkWindStrength;

    private Vector3 Branch1WindDirection;
    private float Branch1WindStrength;
    // Start is called once before the first execution of Update after the MonoBehaviour is created



    void Start()
    {
        if (windManager == null)
        {
            windManager = WindManager.Active;
        }
        WindHistory = new Vector4[22];
        BendValue = new SpringValue(TrunkFreq, TrunkDamp);
        BranchBendValue = new SpringValue(BranchFreq, BranchDamp);
        materials = GetComponent<Renderer>().materials;
        ApplyModelBounds();
    }

    private void ApplyModelBounds()
    {
        ModelData data = JsonUtility.FromJson<ModelData>(modelJson.text);
        foreach (Material material in materials)
        {
            material.SetVector("_HWBakeMin", data.bakeMin);
            material.SetVector("_HWBakeSize", data.bakeSize);
        }
    }

    // Update is called once per frame
    void Update()
    {
        UpdateWindHistory();
        GetWindParams();

        //BendValue.dest = TrunkWindStrength;
        //BranchBendValue.dest = Branch1WindStrength;

        BendValue.value += TrunkWindStrength * Time.deltaTime;
        BranchBendValue.value += Branch1WindStrength * Time.deltaTime;

        BendValue.UpdateValue(Time.deltaTime);
        BranchBendValue.UpdateValue(Time.deltaTime);

        Vector3 noisePosition = transform.position * TrunkNoiseScale
            + TrunkWindDirection * (Time.time * TrunkNoiseSpeed);
        float trunkNoise = Mathf.Clamp01(Mathf.PerlinNoise(noisePosition.x, noisePosition.z));
        float trunkStrength = BendValue.value * (1f + 0.2f * trunkNoise);

        foreach (Material material in materials)
        {
            material.SetVector("_TrunkBendDirection", TrunkWindDirection);
            material.SetFloat("_TrunkBendStrength", trunkStrength);
            material.SetVector("_BranchBendDirection", Branch1WindDirection);
            material.SetFloat("_BranchBendStrength", BranchBendValue.value);
        }
    }

    void ISerializationCallbackReceiver.OnBeforeSerialize() => hasSeparateSprings = true;

    void ISerializationCallbackReceiver.OnAfterDeserialize()
    {
        if (hasSeparateSprings) return;

        // Older components stored one frequency and damping ratio for both springs.
        BranchFreq = TrunkFreq;
        BranchDamp = TrunkDamp;
        hasSeparateSprings = true;
    }

    private void OnValidate()
    {
        if (BendValue != null)
        {
            BendValue.UpdateParams(TrunkFreq, TrunkDamp);
            BranchBendValue.UpdateParams(BranchFreq, BranchDamp);
        }
    }

    private void UpdateWindHistory()
    {
        if (windManager == null) return;

        for (int i = WindHistory.Length - 1; i > 0; i--)
            WindHistory[i] = WindHistory[i - 1];

        Vector3 direction = windManager.WindDirection;
        WindHistory[0] = new Vector4(direction.x, direction.y, direction.z, windManager.WindStrength);
    }

    private void GetWindParams()
    {
        if (windManager != null)
        {
            Vector3 WindDirection0 = new Vector3(WindHistory[Mathf.FloorToInt(FrameDelay)].x, WindHistory[Mathf.FloorToInt(FrameDelay)].y, WindHistory[Mathf.FloorToInt(FrameDelay)].z);
            Vector3 WindDirection1 = new Vector3(WindHistory[Mathf.FloorToInt(FrameDelay) + 1].x, WindHistory[Mathf.FloorToInt(FrameDelay) + 1].y, WindHistory[Mathf.FloorToInt(FrameDelay) + 1].z);
            float windStrength0 = WindHistory[Mathf.FloorToInt(FrameDelay)].w;
            float windStrength1 = WindHistory[Mathf.FloorToInt(FrameDelay) + 1].w;

            Branch1WindDirection = Vector3.Lerp(WindDirection0, WindDirection1, FrameDelay - Mathf.FloorToInt(FrameDelay));
            Branch1WindStrength = Mathf.Lerp(windStrength0, windStrength1, FrameDelay - Mathf.FloorToInt(FrameDelay));

            TrunkWindDirection = WindHistory[0];
            TrunkWindStrength = WindHistory[0].w;
        }
    }
}
