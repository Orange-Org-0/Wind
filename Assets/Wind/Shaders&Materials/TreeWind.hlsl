#ifndef TREE_WIND_INCLUDED
#define TREE_WIND_INCLUDED

float3 TreeWindRotate(float3 value, float3 axis, float sine, float cosine)
{
    return value * cosine + cross(axis, value) * sine
         + axis * dot(axis, value) * (1.0 - cosine);
}

// The trunk starts at the object origin. Rest height is arc length along its centreline.
float3 TreeWindBendAtHeight(float3 pointOS, float restHeight, float height,
    float3 direction, float3 axis, float tipAngle)
{
    float y = clamp(restHeight, 0.0, height);
    float localAngle = tipAngle * (y / height);
    float sine, cosine;
    sincos(localAngle, sine, cosine);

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

float3 TreeWindPosition(float3 positionOS, float3 directionOS, float strength,
    float branchWeight, float pivotHeight, float height, float trunkMaxAngleDegrees)
{
    float3 direction = float3(directionOS.x, 0, directionOS.z);
    float lengthSquared = dot(direction, direction);
    if (height <= 1e-4 || lengthSquared < 1e-12 || strength == 0.0)
        return positionOS;

    direction *= rsqrt(lengthSquared);
    float3 axis = cross(float3(0, 1, 0), direction);
    float tipAngle = radians(clamp(trunkMaxAngleDegrees, 0.0, 100.0)) * clamp(strength, -1.0, 1.0);
    // Every point on a branch follows the same trunk cross-section at the pivot height.
    if (branchWeight >= 1.0)
        return TreeWindBendAtHeight(positionOS, pivotHeight, height, direction, axis, tipAngle);

    float3 trunkPosition = TreeWindBendAtHeight(positionOS, positionOS.y, height, direction, axis, tipAngle);
    if (branchWeight <= 0.0)
        return trunkPosition;

    float3 branchPosition = TreeWindBendAtHeight(positionOS, pivotHeight, height, direction, axis, tipAngle);
    return lerp(trunkPosition, branchPosition, branchWeight);
}

// Existing ASE graphs supply branch wind ports and optionally TipOS and an angle limit.
float3 TreeWind(
    float3 PositionOS, float3 DirectionWS, float Strength,
    float BranchWeight, float3 PivotOS, float TrunkHeight,
    float TrunkMaxAngleDegrees, float BranchMaxAngleDegrees,
    float3 BranchDirectionWS, float BranchStrength,
    float3 TipOS = float3(0, 0, 0), float BranchMaxAngleFromUpDegrees = 180.0)
{
    float3 directionOS = mul((float3x3)UNITY_MATRIX_I_M, DirectionWS);
    float3 bentPosition = TreeWindPosition(PositionOS, directionOS, Strength,
        BranchWeight, PivotOS.y, TrunkHeight, TrunkMaxAngleDegrees);
#if defined(ASE_VERSION) && !defined(ASE_ABSOLUTE_VERTEX_POS)
    return bentPosition - PositionOS;
#else
    return bentPosition;
#endif
}

#endif
