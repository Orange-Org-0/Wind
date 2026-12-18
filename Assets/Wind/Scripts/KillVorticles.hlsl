void KillVorticles(
    inout VFXAttributes attributes,
    in StructuredBuffer<int> KillSourceIDs,
    in int KillCount,
    in int SourceID
)
{
    for (int i = 0; i < KillCount; i++)
    {
        if (KillSourceIDs[i] == SourceID)
        {
            attributes.alive = false;
            break;
        }
    }
}