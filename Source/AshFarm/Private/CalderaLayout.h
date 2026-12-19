#pragma once

#include "CoreMinimal.h"

// North, east, elevation in cm relative to AEclipseBasin::Origin. Keep the
// outer ruins, nests and both other trials anchored to the basin, not the hall.
namespace CalderaLayout
{
    inline const FVector Sanctuary(15000,-12600,1180);
    inline const FVector Regent(291,329,0);
    constexpr double PlinthHeight=1600.;

    inline bool OnNave(const FVector& BasinPosition)
    {
        const FVector Local=BasinPosition-Sanctuary;
        return FMath::Abs(Local.X)<=1000 && FMath::Abs(Local.Y)<=1400 && Local.Z>=0 && Local.Z<=330;
    }

    inline bool AtCounter(const FVector& P,const FVector& Point)
    {
        return FVector::DistSquared2D(P,Point)<=FMath::Square(155.) && FMath::Abs(P.Z-Sanctuary.Z)<225;
    }
}
