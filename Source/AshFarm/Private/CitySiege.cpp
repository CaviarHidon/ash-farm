#include "CitySiege.h"

#include "AshFarmInventorySubsystem.h"
#include "CityStreets.h"
#include "Engine/AssetManager.h"
#include "Engine/GameInstance.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "FarmTerminal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/SpringArmComponent.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"

namespace CitySiege
{
    constexpr int32 MaxRelays=36;
    constexpr int32 MaxAttackers=2;
    constexpr double MinSpacing=16500.;
    bool StreetLevel(UWorld* World,FVector& Site,const FCollisionQueryParams& Query)
    {
        const FVector Up(0,0,66);
        FHitResult Hit;
        if (!World->LineTraceSingleByChannel(Hit,Site+Up,Site-Up,ECC_Pawn,Query)
            || Hit.bStartPenetrating || Hit.ImpactNormal.Z<.89 || FMath::Abs(Hit.ImpactPoint.Z)>34) return false;
        Site.Z=Hit.ImpactPoint.Z+1.;
        return true;
    }

    bool SurveyLot(UWorld* World,FVector& Centre,const FRotator& Facing,const FCollisionQueryParams& Query)
    {
        // Keep the entire footprint off cross streets, in front of no documented entrance,
        // and out from under elevated railways. Test the actual cooked collision as well.
        if (!InfectedStreets::City(Centre) || InfectedStreets::Street(Centre,845.)
            || !StreetLevel(World,Centre,Query)) return false;
        const FVector Origin=Centre+FVector(0,0,744);
        if (World->OverlapBlockingTestByChannel(Origin,Facing.Quaternion(),ECC_Pawn,
                FCollisionShape::MakeBox(FVector(323,384,701)),Query)) return false;
        for (int32 X : {-1,1})
            for (int32 Y : {-1,1})
            {
                FVector Corner=Centre+Facing.RotateVector(FVector(251.*X,328.*Y,-Centre.Z));
                if (InfectedStreets::Protected(Corner) || InfectedStreets::Street(Corner,565.)
                    || InfectedStreets::FindDoor(Corner)!=INDEX_NONE || !StreetLevel(World,Corner,Query)
                    || FMath::Abs(Corner.Z-Centre.Z)>16.) return false;
            }
        for (const auto& Door:InfectedStreets::Doors)
        {
            if (Door.North<Centre.X-1700.) continue;
            if (Door.North>Centre.X+1700.) break;
            if (Door.Lateral(Centre)<535 && FMath::Abs(Door.Along(Centre))<Door.Approach+454.) return false;
        }
        // The socket faces a clear, walkable link to the pavement.
        const auto Mouth=Centre+Facing.Vector()*400.;
        return !World->OverlapBlockingTestByChannel(Mouth+FVector(0,0,148),Facing.Quaternion(),ECC_Pawn,
            FCollisionShape::MakeBox(FVector(113,81,104)),Query);
    }
}

ACitySiegeDirector::ACitySiegeDirector()
{
    PrimaryActorTick.bCanEverTick=true;
}

ACitySiegeDirector* ACitySiegeDirector::Find(const UWorld* World)
{
    auto* Registry=World ? World->GetSubsystem<UCitySiegeRegistry>() : nullptr;
    return Registry ? Registry->Director.Get() : nullptr;
}

ACitySiegeDirector* ACitySiegeDirector::Install(UWorld* World)
{
    if (!World || !World->IsGameWorld()) return nullptr;
    auto* Registry=World->GetSubsystem<UCitySiegeRegistry>();
    if (!Registry) return nullptr;
    if (Registry->Director.IsValid()) return Registry->Director.Get();
    auto* Director=World->SpawnActor<ACitySiegeDirector>();
    if (!Director) return nullptr;
    Registry->Director=Director;
    Director->Random.GenerateNewSeed();
    Director->NextKind=Director->Random.RandRange(0,1);
    // Dynamic titan geometry shares these material scans with vehicle bodywork.
    TArray<FSoftObjectPath> Assets;
    for (const TCHAR* Name:{TEXT("Caldera/MI_Relic_dark"),TEXT("Caldera/MI_Relic_oxblood"),
             TEXT("Caldera/MI_Relic_jade"),TEXT("Caldera/MI_Relic_zinc"),TEXT("Materials/M_old_paint"),
             TEXT("Materials/M_fault_amber"),TEXT("Materials/M_fault_cyan"),
             TEXT("Materials/M_aether"),TEXT("Materials/M_amber_arc")})
    {
        const FString Package=FString(TEXT("/Game/0_/Warehouse/Greyline/"))+Name;
        Assets.Emplace(Package+TEXT(".")+FPackageName::GetShortName(Package));
    }
    Director->Library=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Assets));
    return Director;
}

ACityRelay* ACitySiegeDirector::Survey(FVector Player)
{
    if (Relays.Num()>=CitySiege::MaxRelays) return nullptr;
    // Try several randomly selected real road segments per survey. No per-frame map scan.
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(RelaySurvey),false);
    for (int32 N=0;N<24;++N)
    {
        const FVector Probe=Player+FRotator(0,Random.FRandRange(-180,180),0).Vector()*Random.FRandRange(5100,12700);
        const InfectedStreets::FSegment* Segment=nullptr;
        double Distance=FMath::Square(2480.);
        InfectedStreets::VisitNearby(Probe,2480.,[&](const InfectedStreets::FSegment& S)
        {
            const double D=FVector::DistSquared2D(S.Project(Probe),Probe);
            if (D<Distance && S.Radius>=397)
            {
                Segment=&S;
                Distance=D;
            }
            return false;
        });
        if (!Segment) continue;
        const FVector Axis(Segment->DX,Segment->DY,0);
        const FVector Side=FVector(-Axis.Y,Axis.X,0).GetSafeNormal();
        FVector Road=FVector(Segment->North,Segment->East,0)+Axis*Random.FRandRange(.17f,.83f);
        if (FVector::Dist2D(Road,Player)<3500. || InfectedStreets::Protected(Road)) continue;
        if (Relays.ContainsByPredicate([Road](const ACityRelay* Site)
            { return FVector::DistSquared2D(Site->Road,Road)<FMath::Square(CitySiege::MinSpacing); })) continue;
        if (!CitySiege::StreetLevel(GetWorld(),Road,Query)) continue;
        const float Sign=Random.RandRange(0,1)?1.f:-1.f;
        for (double Factor : {1.,-1.})
        {
            const FVector Normal=Side*(Sign*Factor);
            const FRotator Yaw=(-Normal).Rotation();
            FVector Centre=FVector(Road.X,Road.Y,0)+Normal*(Segment->Radius+Random.FRandRange(478,648));
            if (!CitySiege::SurveyLot(GetWorld(),Centre,Yaw,Query)) continue;
            auto* Relay=GetWorld()->SpawnActor<ACityRelay>(Centre,Yaw);
            if (!Relay) return nullptr;
            Relays.Add(Relay);
            Relay->Construct(Road,Relays.Num());
            UE_LOG(LogTemp,Display,TEXT("CitySiege relay %d  plot %s  lane %s"),Relays.Num(),
                *Centre.ToString(),*Road.ToString());
            return Relay;
        }
    }
    return nullptr;
}

ACityTitan* ACitySiegeDirector::Raid(ACityRelay* Site,bool bAir)
{
    if (!IsValid(Site) || Site->IsMoving() || Site->Floors==0 || Site->Attacker.IsValid() ||
        Site->Cooldown>0.f || Titans.Num()>=CitySiege::MaxAttackers) return nullptr;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(TitanRoom),false);
    FVector Arrival;
    if (bAir)
    {
        const FVector Above=Site->Road+FVector(0,0,2070);
        if (GetWorld()->OverlapBlockingTestByChannel(Above,Site->GetActorQuat(),ECC_Pawn,
            FCollisionShape::MakeBox(FVector(772,1510,669)),Query)) return nullptr;
        Arrival=Site->Road+FVector(0,0,2530);
    }
    else
    {
        const double Sign=Random.RandRange(0,1)?1.:-1.;
        const FVector Height(0,0,427);
        const auto Sweep=FCollisionShape::MakeBox(FVector(357,424,380));
        bool bOpen=false;
        for (double Side : {Sign,-Sign})
        {
            Arrival=Site->Road+Site->GetActorRightVector()*(Side*1480.);
            Arrival.Z=0.;
            if (!CitySiege::StreetLevel(GetWorld(),Arrival,Query)) continue;
            FHitResult Hit;
            if (!GetWorld()->SweepSingleByChannel(Hit,Arrival+Height,Site->Road+Height,Site->GetActorQuat(),ECC_Pawn,Sweep,Query))
            {
                bOpen=true;
                break;
            }
        }
        if (!bOpen) return nullptr;
    }
    auto* Actor=GetWorld()->SpawnActor<ACityTitan>(Arrival,(Site->Road-Arrival).GetSafeNormal2D().Rotation());
    if (!Actor) return nullptr;
    if (!Actor->Configure(Site,bAir,Arrival))
    {
        Actor->Destroy();
        return nullptr;
    }
    Titans.Add(Actor);
    UE_LOG(LogTemp,Display,TEXT("CitySiege %s approaches %s"),*Actor->GetVariant().ToString(),*Site->GetActorLocation().ToString());
    return Actor;
}

int32 ACitySiegeDirector::GetActiveCount() const
{
    int32 Count=0;
    for (const auto& Unit:Titans) if (IsValid(Unit) && !Unit->IsDead()) ++Count;
    return Count;
}

FString ACitySiegeDirector::GetWarning() const
{
    auto* Unit=Closest.Get();
    auto* PC=Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController());
    if (!PC || !PC->GetPawn() || !PC->Exploring() || PC->IsIncapacitated()) return {};
    const FVector P=PC->GetPawn()->GetActorLocation();
    if (InfectedStreets::Protected(P)) return {};
    const ACityRelay* Damaged=nullptr;
    if (!Unit || Unit->IsDead() || !Unit->Target.IsValid())
    {
        double Best=FMath::Square(14500.);
        for (const auto& Site:Relays)
        {
            if (!IsValid(Site) || (Site->GetFloors()==3 && !Site->Pending)) continue;
            const double D=FVector::DistSquared(P,Site->GetActorLocation());
            if (D<Best) { Best=D; Damaged=Site; }
        }
        if (!Damaged) return {};
    }
    const FVector Offset=(Damaged?Damaged->GetActorLocation():Unit->GetAimPoint())-P;
    FVector Eye;
    FRotator Rotation;
    PC->GetPlayerViewPoint(Eye,Rotation);
    const float Bearing=FRotator::NormalizeAxis(float(Offset.Rotation().Yaw-Rotation.Yaw));
    const auto* Arrow=FMath::Abs(Bearing)>134?TEXT("Behind"):Bearing>31?TEXT("Right"):Bearing<-31?TEXT("Left"):TEXT("Ahead");
    if (Damaged)
        return FString::Printf(TEXT("Relay   %s %d m   /   %s"),Arrow,FMath::RoundToInt(Offset.Size()*.01),*Damaged->GetPrompt());
    if (Unit->Phase==ACityTitan::EPhase::Charge && Unit->bHunting)
        return Unit->bFlying?TEXT("Storm Sail   /   Clear the lightning ring"):TEXT("Railbreaker   /   Leave the shockwave");
    return FString::Printf(TEXT("%s   %s %d m   /   Relay %d of 3"),*Unit->GetVariant().ToString(),Arrow,
        FMath::RoundToInt(Offset.Size()*.01),Unit->Target->Floors);
}

void ACitySiegeDirector::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC=Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController());
    if (!PC || !PC->GetPawn()) return;
    const float Dt=FMath::Min(.15f,DeltaSeconds/FMath::Max(.01f,UGameplayStatics::GetGlobalTimeDilation(this)));
    for (const auto& Site:Relays) if (IsValid(Site)) Site->Step(Dt);
    const FVector P=PC->GetPawn()->GetActorLocation();
    const bool bOutsideBase=PC->Exploring() && !InfectedStreets::Protected(P);
    const bool bActive=bOutsideBase && !PC->IsIncapacitated() && !(PC->Terminal && PC->Terminal->Modal());
    Closest.Reset();
    double Best=20100.;
    for (int32 I=Titans.Num()-1;I>=0;--I)
    {
        auto* Unit=Titans[I].Get();
        if (!IsValid(Unit)) { Titans.RemoveAtSwap(I); continue; }
        const double Range=FVector::Dist2D(P,Unit->GetActorLocation());
        if (!Unit->Target.IsValid() || Range>30600. || (Unit->IsDead() && Unit->Timer<=0.f))
        {
            if (auto* Site=Unit->Target.Get())
            {
                Site->Attacker.Reset();
                Site->Cooldown=FMath::Max(45.f,Site->Cooldown);
            }
            Titans.RemoveAtSwap(I);
            Unit->Destroy();
            continue;
        }
        if (Unit->IsDead() || (bActive && Range<20100.)) Unit->Step(Dt,PC);
        if (bActive && !Unit->IsDead() && Range<Best) { Closest=Unit; Best=Range; }
    }
    SurveyDelay=FMath::Max(0.f,SurveyDelay-Dt);
    NextRaid=FMath::Max(0.f,NextRaid-Dt);
    if (!bActive || P.Z>24500. || P.Z<-150. || (Library && !Library->HasLoadCompleted())
        || NextRaid>0.f || SurveyDelay>0.f || Titans.Num()>=CitySiege::MaxAttackers) return;
    SurveyDelay=1.6f;
    if (!InfectedStreets::City(FVector(P.X,P.Y,0))) return;
    ACityRelay* Site=nullptr;
    double Nearest=16400.;
    for (const auto& Existing:Relays)
    {
        if (Existing->Attacker.IsValid() || !Existing->Floors || Existing->IsMoving() || Existing->Cooldown>0.f) continue;
        const double Dist=FVector::Dist2D(P,Existing->Road);
        if (Dist>2700. && Dist<Nearest) { Site=Existing; Nearest=Dist; }
    }
    if (!Site) Site=Survey(P);
    if (!Site) return;
    auto* Unit=Raid(Site,NextKind!=0);
    if (!Unit) Unit=Raid(Site,NextKind==0);
    if (!Unit) { Site->Cooldown=40.f; return; }
    NextKind=Unit->bFlying?0:1;
    NextRaid=Random.FRandRange(48.f,78.f);
}
