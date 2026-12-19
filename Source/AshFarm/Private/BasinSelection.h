#pragma once

#include "BasinAnimal.h"

namespace Basin
{
    // Use one compact table for both the runtime and the geographic tests.
    // Construct FNames at registration time, after the engine has started.
    struct FSurveyedRange
    {
        int32 Leader;
        const TCHAR* Kind;
        const TCHAR* Label;
        int32 North,East,Altitude,Yaw;
    };
    inline constexpr FSurveyedRange SurveyedRanges[] = {
#define RANGE(Id,Kind,Label,X,Y,Z,Yaw) {Id*10,TEXT(#Kind),TEXT(Label),X,Y,Z,Yaw},
#include "WildRanges.inl"
#undef RANGE
    };
    inline int32 FamilySize(FName Species,int32 Leader)
    {
        if (Species=="Moth") return 5;
        if (Species=="Maw" || Species=="Veil") return 3;
        return 3+(Leader/10)%2;
    }

    constexpr int32 MaxFamilies=7;
    constexpr double ArrivalRadius=19000.;
    constexpr double DepartureRadius=23000.;
    constexpr double NearbyRadius=4500.;
    constexpr int32 MaxNearbyFamilies=3;
    constexpr int32 SparseThreshold=15;
    // Leave room for a nearby family that has to stay during a quieter window.
    inline int32 TargetSize(int32 Window) { return 18+(Window*3+Window/4)%4; }

    inline bool InSeason(FName Kind,int32 Minute)
    {
        if (Kind=="Maw") return Minute>=960 || Minute<420;
        if (Kind=="Veil") return Minute<360 || Minute>=1140;
        if (Kind=="Crane") return Minute>=330 && Minute<1150;
        if (Kind=="Kite") return Minute>=420 && Minute<1080;
        if (Kind=="Moth") return Minute<450 || Minute>=1080;
        return FBehaviour::Awake(Kind,Minute);
    }

    struct FCandidate
    {
        int32 Id;
        FName Species;
        int32 Size;
        double Range;
        bool Resident;
        bool Protected;
        double Priority=0.;
    };

    // Reproducible 90-minute windows. Distance, occupancy and time of day change
    // the odds, with a strong preference for waking animals at comparable ranges.
    inline TArray<int32> SelectFamilies(TArray<FCandidate> Pool,int32 Day,int32 Minute)
    {
        const int32 Window=(Day-1)*16+Minute/90;
        const int32 Target=TargetSize(Window);
        // Choose by the midpoint so a sunrise inside a window doesn't cause
        // a second reshuffle. Active animals still respond to the exact minute.
        const int32 Midpoint=(Minute/90)*90+45;
        for (auto& C:Pool)
        {
            FRandomStream Stream(C.Id*1543+Window*7919);
            // Mix the seed before sampling, so successive windows don't rotate in lockstep.
            Stream.GetUnsignedInt();
            C.Priority=Stream.FRand()*5200. - C.Range*.54 +
                (InSeason(C.Species,Midpoint)?4100.:0.) + (C.Resident?1150.:0.);
        }
        Pool.Sort([](const FCandidate& A,const FCandidate& B)
        {
            if (A.Protected!=B.Protected) return A.Protected;
            return A.Priority==B.Priority ? A.Id<B.Id : A.Priority>B.Priority;
        });

        TArray<int32> Chosen;
        TMap<FName,int32> Kinds;
        TArray<const FCandidate*> DistantPairs;
        int32 Count=0,Local=0;
        bool HasMonster=false;
        for (const auto& C:Pool)
        {
            if (C.Range>(C.Resident?DepartureRadius:ArrivalRadius)) continue;
            if (Chosen.Num()>=MaxFamilies || Count+C.Size>ABasinAnimal::PopulationLimit()) continue;
            const bool Monster=C.Species=="Maw" || C.Species=="Veil";
            if (Monster && HasMonster) continue;
            if (!C.Protected && (Count+C.Size>Target || (C.Range<NearbyRadius && Local>=MaxNearbyFamilies))) continue;
            if (!C.Protected && Kinds.Contains(C.Species) && C.Range>3500.)
            {
                // Sparse districts may have several distant roosts of one
                // species. Give other species the first chance at a slot.
                if (C.Range>=NearbyRadius) DistantPairs.Add(&C);
                continue;
            }
            Chosen.Add(C.Id);
            ++Kinds.FindOrAdd(C.Species);
            Count+=C.Size;
            HasMonster|=Monster;
            if (C.Range<NearbyRadius) ++Local;
        }
        for (const auto* C:DistantPairs)
        {
            if (Chosen.Num()>=MaxFamilies || Count>=SparseThreshold) break;
            if (Count+C->Size>Target || Count+C->Size>ABasinAnimal::PopulationLimit() || Kinds[C->Species]>=2) continue;
            Chosen.Add(C->Id);
            ++Kinds[C->Species];
            Count+=C->Size;
        }
        return Chosen;
    }
}
