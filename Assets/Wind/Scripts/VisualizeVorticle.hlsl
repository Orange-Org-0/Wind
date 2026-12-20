void VisualizeVorticle(
    inout VFXAttributes attributes,
    in StructuredBuffer<Vorticle> VorticleBuffer,
    in StructuredBuffer<uint> AliveCount,
    in uint bufferIndex)
{
    // Keep the particle alive so this slot can be reused.
    if (bufferIndex >= AliveCount[0])
    {
        attributes.position = float3(0, 0, 0);
        attributes.size = 0;
        return;
    }

    Vorticle v = VorticleBuffer[bufferIndex];
    attributes.position = v.position;
    attributes.size = 2.0 * v.size; // Radius to diameter for a unit sphere.
}
