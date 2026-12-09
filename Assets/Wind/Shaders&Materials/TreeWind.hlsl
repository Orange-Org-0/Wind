#ifndef TREE_WIND_INCLUDED
#define TREE_WIND_INCLUDED

float3 TreeWindRotate(float3 value, float3 axis, float sine, float cosine)
{
    return value * cosine + cross(axis, value) * sine
         + axis * dot(axis, value) * (1.0 - cosine);
}

// The trunk starts at the object origin. Rest height is arc length along its centreline.
float3 TreeWindBendAtHeight(float3 pointOS, float restHeight, float height,
    float3 direction, float3 axis, float tipAngle, out float2 rotation)
{
    float y = clamp(restHeight, 0.0, height);
    float localAngle = tipAngle * (y / height);
    float sine, cosine;
    sincos(localAngle, sine, cosine);
    rotation = float2(sine, cosine);

    // Use the limits of sin(a)/a and (1-cos(a))/a near the straight pose.
    float squared = localAngle * localAngle;
    float sinc = abs(localAngle) < 0.01
        ? 1.0 - squared / 6.0 + squared * squared / 120.0
        : sine / localAngle;
    float cosc = abs(localAngle) < 0.01
        ? localAngle * (0.5 - squared / 24.0 + squared * squared / 720.0)
        : (1.0 - cosine) / localAngle;

    float3 centre = y * (float3(0, 1, 0) * sinc + direction * cosc);
    float3 offset = pointOS - float3(0, y, 0);
    return centre + TreeWindRotate(offset, axis, sine, cosine);
}

float3 TreeWindFollowTrunk(float3 positionOS, float3 directionOS, float strength,
    float branchWeight, float pivotHeight, float height, float trunkMaxAngleDegrees,
    out float3 axis, out float2 pivotRotation)
{
    axis = float3(0, 0, 0);
    pivotRotation = float2(0, 1);
    float3 direction = float3(directionOS.x, 0, directionOS.z);
    float lengthSquared = dot(direction, direction);
    if (height <= 1e-4 || lengthSquared < 1e-12 || strength == 0.0)
        return positionOS;

    direction *= rsqrt(lengthSquared);
    axis = cross(float3(0, 1, 0), direction);
    float tipAngle = radians(clamp(trunkMaxAngleDegrees, 0.0, 100.0)) * clamp(strength, -1.0, 1.0);
    if (branchWeight >= 1.0)
        return TreeWindBendAtHeight(positionOS, pivotHeight, height, direction, axis, tipAngle, pivotRotation);

    float2 vertexRotation;
    float3 trunkPosition = TreeWindBendAtHeight(positionOS, positionOS.y, height, direction, axis, tipAngle, vertexRotation);
    if (branchWeight <= 0.0)
        return trunkPosition;

    float3 branchPosition = TreeWindBendAtHeight(positionOS, pivotHeight, height, direction, axis, tipAngle, pivotRotation);
    return lerp(trunkPosition, branchPosition, branchWeight);
}

// Both input vectors start at the followed pivot. Its translation cancels in the difference.
float3 TreeWindBranchOffset(float3 armOS, float3 pivotToTipOS, float3 windWS)
{
    float3 branchWS = mul((float3x3)UNITY_MATRIX_M, pivotToTipOS);
    float branchLengthSq = dot(branchWS, branchWS);
    float windLengthSq = dot(windWS, windWS);
    if (branchLengthSq < 1e-12 || windLengthSq < 1e-12)
        return float3(0, 0, 0);

    branchWS *= rsqrt(branchLengthSq);
    windWS *= rsqrt(windLengthSq);
    float3 axis = cross(branchWS, windWS);
    float sine = length(axis);
    float cosine = clamp(dot(branchWS, windWS), -1.0, 1.0);
    if (sine > 1e-6)
        axis /= sine;
    else
    {
        if (cosine >= 0.0)
            return float3(0, 0, 0);
        // Exactly opposite directions have no unique rotation axis.
        float3 reference = abs(branchWS.y) < 0.9 ? float3(0, 1, 0) : float3(1, 0, 0);
        axis = normalize(cross(branchWS, reference));
        sine = 0.0;
        cosine = -1.0;
    }

    float3 armWS = mul((float3x3)UNITY_MATRIX_M, armOS);
    float3 rotatedArmWS = TreeWindRotate(armWS, axis, sine, cosine);
    // 枝条自转整体取 60%；以 90° 为基准，小夹角的倍率更高，大夹角的倍率更低。
    float angleFraction = degrees(atan2(sine, cosine)) / 180.0;
    float angleGain = 1.5 / (1.0 + angleFraction);
    return mul((float3x3)UNITY_MATRIX_I_M, rotatedArmWS - armWS) * (0.6 * angleGain);
}

float3 TreeWind(
    float3 PositionOS, float3 DirectionWS, float Strength,
    float BranchWeight, float3 PivotOS, float TrunkHeight,
    float TrunkMaxAngleDegrees, float BranchMaxAngleDegrees,
    float3 BranchDirectionWS, float BranchStrength,
    float3 TipOS, float BranchMaxAngleFromUpDegrees = 180.0)
{
    float3 directionOS = mul((float3x3)UNITY_MATRIX_I_M, DirectionWS);
    float3 trunkAxis;
    float2 pivotRotation;
    float3 followOS = TreeWindFollowTrunk(PositionOS, directionOS, Strength,
        BranchWeight, PivotOS.y, TrunkHeight, TrunkMaxAngleDegrees, trunkAxis, pivotRotation);

    float3 branchOffsetOS = float3(0, 0, 0);
    if (BranchWeight > 0.0 && BranchStrength != 0.0)
    {
        float3 armOS = TreeWindRotate(PositionOS - PivotOS, trunkAxis, pivotRotation.x, pivotRotation.y);
        float3 pivotToTipOS = TreeWindRotate(TipOS - PivotOS, trunkAxis, pivotRotation.x, pivotRotation.y);
        branchOffsetOS = TreeWindBranchOffset(armOS, pivotToTipOS, BranchDirectionWS);
    }

    float3 weightedOffsetOS = branchOffsetOS * (saturate(BranchWeight) * BranchStrength);
#if defined(ASE_VERSION) && !defined(ASE_ABSOLUTE_VERTEX_POS)
    return (followOS - PositionOS) + weightedOffsetOS;
#else
    return followOS + weightedOffsetOS;
#endif
}

// Older ASE graphs have no baked tip and use trunk follow only.
float3 TreeWind(
    float3 PositionOS, float3 DirectionWS, float Strength,
    float BranchWeight, float3 PivotOS, float TrunkHeight,
    float TrunkMaxAngleDegrees, float BranchMaxAngleDegrees,
    float3 BranchDirectionWS, float BranchStrength)
{
    return TreeWind(PositionOS, DirectionWS, Strength, BranchWeight, PivotOS, TrunkHeight,
        TrunkMaxAngleDegrees, BranchMaxAngleDegrees, BranchDirectionWS, 0.0, PivotOS);
}

#endif
