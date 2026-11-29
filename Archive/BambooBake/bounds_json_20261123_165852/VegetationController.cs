using UnityEngine;

public class VegetationController : MonoBehaviour
{
    [HideInInspector] public SpringValue BendValue;
    [HideInInspector] public SpringValue BranchBendValue;
    public WindManager windManager;
    public float BendFrequency = 1.0f;
    public float BendDampingRatio = 0.5f;
    public Material mat;
    public TextAsset modelJson;

    [System.Serializable]
    private class ModelData
    {
        public Vector3[] vertices;
    }
    [Range(0.0f, 8f)] public float FrameDelay = 0.0f;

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
        BendValue = new SpringValue(BendFrequency, BendDampingRatio);
        BranchBendValue = new SpringValue(BendFrequency, BendDampingRatio);
        Renderer renderer = GetComponent<Renderer>();
        if (renderer != null)
            mat = renderer.material;
        ApplyModelBounds();
    }

    private void ApplyModelBounds()
    {
        ModelData data = JsonUtility.FromJson<ModelData>(modelJson.text);
        Bounds bounds = new Bounds(data.vertices[0], Vector3.zero);
        foreach (Vector3 vertex in data.vertices)
            bounds.Encapsulate(vertex);

        mat.SetVector("_HWBakeMin", bounds.min);
        mat.SetVector("_HWBakeSize", bounds.size);
    }

    // Update is called once per frame
    void Update()
    {
        GetWindParams();

        //BendValue.dest = TrunkWindStrength;
        //BranchBendValue.dest = Branch1WindStrength;

        BendValue.value += TrunkWindStrength * Time.deltaTime;
        BranchBendValue.value += Branch1WindStrength * Time.deltaTime;

        BendValue.UpdateValue(Time.deltaTime);
        BranchBendValue.UpdateValue(Time.deltaTime);

        mat.SetVector("_TrunkBendDirection", TrunkWindDirection);
        mat.SetFloat("_TrunkBendStrength", BendValue.value);
        mat.SetVector("_BranchBendDirection", Branch1WindDirection);
        mat.SetFloat("_BranchBendStrength", BranchBendValue.value);
    }

    private void OnValidate()
    {
        if (BendValue != null)
        {
            BendValue.UpdateParams(BendFrequency, BendDampingRatio);
            BranchBendValue.UpdateParams(BendFrequency, BendDampingRatio);
        }
    }

    private void GetWindParams()
    {
        if (windManager != null)
        {
            Vector3 WindDirection0 = new Vector3(windManager.WindHistory[Mathf.FloorToInt(FrameDelay)].x, windManager.WindHistory[Mathf.FloorToInt(FrameDelay)].y, windManager.WindHistory[Mathf.FloorToInt(FrameDelay)].z);
            Vector3 WindDirection1 = new Vector3(windManager.WindHistory[Mathf.FloorToInt(FrameDelay) + 1].x, windManager.WindHistory[Mathf.FloorToInt(FrameDelay) + 1].y, windManager.WindHistory[Mathf.FloorToInt(FrameDelay) + 1].z);
            float windStrength0 = windManager.WindHistory[Mathf.FloorToInt(FrameDelay)].w;
            float windStrength1 = windManager.WindHistory[Mathf.FloorToInt(FrameDelay) + 1].w;

            Branch1WindDirection = Vector3.Lerp(WindDirection0, WindDirection1, FrameDelay - Mathf.FloorToInt(FrameDelay));
            Branch1WindStrength = Mathf.Lerp(windStrength0, windStrength1, FrameDelay - Mathf.FloorToInt(FrameDelay));

            TrunkWindDirection = windManager.WindHistory[0];
            TrunkWindStrength = windManager.WindHistory[0].w;
        }
    }
}
