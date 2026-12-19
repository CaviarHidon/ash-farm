#pragma once

#include "CoreMinimal.h"
#include "Algo/BinarySearch.h"

namespace InfectedStreets
{
    // One bit per street edge, in the coordinates of ny_plan. UE +X is north.
    struct FRow { uint32 East, North, Blocks; };
    inline constexpr FRow Grid[] = {
#include "CityRoads.inl"
    };

    inline bool Mask(int32 East, int32 North, uint32 FRow::* Field)
    {
        return East>=0 && East<32 && North>=-14 && North<int32(UE_ARRAY_COUNT(Grid))-14
            && ((Grid[North+14].*Field) & (1u<<East))!=0;
    }

    inline bool Protected(const FVector& P)
    {
        // Farm rectangle, plus its four approach streets and the rover bay.
        return P.X>=-11800 && P.X<=7700 && FMath::Abs(P.Y)<=6500;
    }

    inline bool Street(const FVector& P, double HalfWidth=480.)
    {
        if (Protected(P) || FMath::Abs(P.Z)>100.) return false;
        const double E=P.Y/4800.+13., N=P.X/4000.-9.5;
        const int32 I=FMath::RoundToInt(E), J=FMath::RoundToInt(N);
        return (FMath::Abs(N-J)*4000.<=HalfWidth && Mask(FMath::FloorToInt(E),J,&FRow::East)) ||
               (FMath::Abs(E-I)*4800.<=HalfWidth && Mask(I,FMath::FloorToInt(N),&FRow::North));
    }

    inline bool City(const FVector& P)
    {
        return !Protected(P) && P.Z>=-100 && P.Z<=400 &&
            (Mask(FMath::FloorToInt(P.Y/4800.+13.),FMath::FloorToInt(P.X/4000.-9.5),&FRow::Blocks)
             || Street(FVector(P.X,P.Y,0),610.));
    }

    inline FVector Snap(FVector P, bool bNorth, double Offset)
    {
        if (bNorth) P.Y=FMath::RoundToDouble(P.Y/4800.)*4800.+Offset;
        else P.X=FMath::RoundToDouble((P.X-2000.)/4000.)*4000.+2000.+Offset;
        P.Z=0;
        return P;
    }

    // The same ground-floor approach, threshold and aisle as ny_access. Next to a
    // shopfront, use the centre of its opening rather than steering at a window.
    struct FDoor
    {
        int32 North, East;
        int16 Axis, Approach, Depth;
        FVector Centre() const { return FVector(North,East,14); }
        FVector Inward() const { return Axis==2 ? FVector::RightVector : FVector(Axis,0,0); }
        double Along(const FVector& P) const { return FVector::DotProduct(P-Centre(),Inward()); }
        double Lateral(const FVector& P) const { return FMath::Abs(Axis==2 ? P.X-North : P.Y-East); }

        FVector Waypoint(const FVector& Here, const FVector& Destination, bool bEntering) const
        {
            const double Progress=Along(Here)*(bEntering?1.:-1.);
            const FVector Travel=bEntering ? Inward() : -Inward();
            const int32 Landing=bEntering ? Approach : 148;
            if (Progress < -Landing-25 || (Progress < -50 && Lateral(Here)>28))
                return Centre()-Travel*Landing;
            if (Progress<112) return Centre()+Travel*145;
            return Destination;
        }
    };

    inline constexpr FDoor Doors[] = {
#include "CityDoors.inl"
    };

    inline int32 FindDoor(const FVector& P)
    {
        if (!City(P) || Street(FVector(P.X,P.Y,0),400.)) return INDEX_NONE;
        int32 Best=INDEX_NONE;
        double Score=MAX_dbl;
        const int32 Start=int32(Algo::LowerBoundBy(Doors,FMath::FloorToInt(P.X)-1950,&FDoor::North));
        for (int32 I=Start; I<int32(UE_ARRAY_COUNT(Doors)) && Doors[I].North<=P.X+1950; ++I)
        {
            const auto& Door=Doors[I];
            const double Side=Door.Lateral(P);
            if (Side>840) continue;
            const double Inside=Door.Along(P);
            if (Inside<-24 || Inside>Door.Depth+540) continue;
            const double Cost=Side+FMath::Abs(Inside)*.24;
            if (Cost<Score) { Best=I; Score=Cost; }
        }
        return Best;
    }
}
