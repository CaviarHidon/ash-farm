#pragma once

#include "CoreMinimal.h"
#include "Algo/BinarySearch.h"

namespace InfectedStreets
{
    // One bit per street edge, in the coordinates of ny_plan. UE +X is north.
    struct FRow { uint32 East, North, Blocks; };
    struct FSegment
    {
        int32 North, East;
        int16 DX, DY, Radius;
        bool bNorth;

        FVector Project(const FVector& P) const
        {
            const FVector Start(North,East,0), Delta(DX,DY,0);
            const double T=FVector::DotProduct(P-Start,Delta)/Delta.SizeSquared();
            return Start+Delta*FMath::Clamp(T,0.,1.);
        }
    };
#include "CityRoads.inl"

    template <typename Predicate>
    inline bool VisitNearby(const FVector& P,double Radius,Predicate Test)
    {
        const int32 MinX=FMath::Max(0,FMath::FloorToInt((P.X-Radius)/TileSize)-TileMinX);
        const int32 MinY=FMath::Max(0,FMath::FloorToInt((P.Y-Radius)/TileSize)-TileMinY);
        const int32 MaxX=FMath::Min(TileCountX-1,FMath::FloorToInt((P.X+Radius)/TileSize)-TileMinX);
        const int32 MaxY=FMath::Min(TileCountY-1,FMath::FloorToInt((P.Y+Radius)/TileSize)-TileMinY);
        for (int32 X=MinX; X<=MaxX; ++X)
            for (int32 Y=MinY; Y<=MaxY; ++Y)
            {
                const int32 Tile=X*TileCountY+Y;
                for (int32 I=TileStarts[Tile]; I<TileStarts[Tile+1]; ++I)
                    if (Test(Segments[TileIndices[I]])) return true;
            }
        return false;
    }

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
        return VisitNearby(P,HalfWidth,[&](const FSegment& S)
        {
            // Preserve each behaviour's curb margin on narrow residential bends.
            const double Limit=HalfWidth+S.Radius-500.;
            return Limit>0 && FVector::DistSquared2D(P,S.Project(P))<=FMath::Square(Limit);
        });
    }

    inline bool City(const FVector& P)
    {
        return !Protected(P) && P.Z>=-100 && P.Z<=400 &&
            (Mask(FMath::FloorToInt(P.Y/4800.+13.),FMath::FloorToInt(P.X/4000.-9.5),&FRow::Blocks)
             || Street(FVector(P.X,P.Y,0),610.));
    }

    inline FVector Snap(FVector P, bool bNorth, double Offset)
    {
        P.Z=0;
        FVector Result=P;
        double Best=MAX_dbl;
        VisitNearby(P,2400.,[&](const FSegment& S)
        {
            const FVector Foot=S.Project(P);
            const double Distance=FVector::DistSquared2D(P,Foot);
            // Prefer the requested orientation at junctions. At a T or an
            // elbow, fall back to the remaining real lane.
            const double Cost=Distance+(S.bNorth==bNorth ? 0. : FMath::Square(2400.));
            if (Distance<=FMath::Square(2400.) && Cost<Best)
            {
                const FVector Across=S.bNorth ? FVector(-S.DY,S.DX,0) : FVector(S.DY,-S.DX,0);
                Result=Foot+Across.GetSafeNormal()*Offset;
                Best=Cost;
            }
            return false;
        });
        return Result;
    }

    // The same ground-floor approach, threshold and aisle as ny_access. Next to a
    // shopfront, use the centre of its opening rather than steering at a window.
    struct FDoor
    {
        int32 North, East;
        int16 DirX, DirY, Approach, Depth;
        FVector Centre() const { return FVector(North,East,14); }
        FVector Inward() const { return FVector(DirX/32767.,DirY/32767.,0); }
        double Along(const FVector& P) const { return FVector::DotProduct(P-Centre(),Inward()); }
        double Lateral(const FVector& P) const { return FMath::Abs(((P.X-North)*DirY-(P.Y-East)*DirX)/32767.); }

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
        // A rotated aisle can extend by sqrt((1400+540)^2+840^2) in X.
        const int32 Start=int32(Algo::LowerBoundBy(Doors,FMath::FloorToInt(P.X)-2120,&FDoor::North));
        for (int32 I=Start; I<int32(UE_ARRAY_COUNT(Doors)) && Doors[I].North<=P.X+2120; ++I)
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
