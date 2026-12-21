#include "NightWatch.h"
#include "CityInfected.h"
#include "FarmPlayerController.h"
#include "FarmSeason.h"
#include "FarmTerminal.h"
#include "AshFarmInventorySubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Engine/StreamableManager.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/Pawn.h"
#include "ExpeditionLoadout.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

namespace WatchRules
{
    constexpr int32 Limit=8;
    constexpr int32 Strength[]={80,112,144};
    static FIntPoint Cell(FVector P)
    {
        return {FMath::FloorToInt32(P.X/112.),FMath::FloorToInt32(P.Y/112.)};
    }
    static UAshFarmInventorySubsystem* Stock(UWorld* W)
    {
        auto* Session=W ? W->GetGameInstance() : nullptr;
        return Session ? Session->GetSubsystem<UAshFarmInventorySubsystem>() : nullptr;
    }
    static bool Floor(UWorld* W,FVector& At)
    {
        FHitResult Hit;
        const FVector Up(0,0,62);
        At.Z=0;
        if (!W->LineTraceSingleByChannel(Hit,At+Up,At-Up,ECC_Pawn) ||
            Hit.bStartPenetrating || Hit.ImpactNormal.Z<.93 || FMath::Abs(Hit.ImpactPoint.Z)>26) return false;
        At.Z=Hit.ImpactPoint.Z+1.5;
        return true;
    }
}
ANightWatch::ANightWatch()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickInterval=.033f;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("RaidOrigin")));
}
ANightWatch* ANightWatch::Find(const UWorld* W)
{
    auto* Registry=W ? W->GetSubsystem<UCityInfectedRegistry>() : nullptr;
    return Registry ? Registry->Watch.Get() : nullptr;
}
void ANightWatch::Install(UWorld* W,bool Estate)
{
    auto* Registry=W ? W->GetSubsystem<UCityInfectedRegistry>() : nullptr;
    if (!Registry || Registry->Watch.IsValid()) return;
    if (auto* Watch=W->SpawnActor<ANightWatch>())
    {
        Watch->Sign=Estate ? -1 : 1;
        Watch->Gate=Estate ? FVector(-9110,0,0) : FVector(4930,650,0);
        // Matched to the two truss posts. Cross the beams to separate dark
        // silhouettes at night without casting hundreds of dynamic shadows.
        if (Estate)
            for (int32 Side:{-1,1})
            {
                auto* Lamp=NewObject<USpotLightComponent>(Watch);
                Lamp->SetupAttachment(Watch->GetRootComponent());
                Lamp->SetRelativeLocation(Watch->Gate+FVector(-80,Side*465,596));
                Lamp->SetRelativeRotation(FVector(-2040,-Side*640,-510).Rotation());
                Lamp->SetIntensityUnits(ELightUnits::Candelas);
                Lamp->SetIntensity(Side<0?2350.f:1800.f);
                Lamp->SetLightColor(Side<0?FLinearColor(.30f,.60f,1.f):FLinearColor(1.f,.47f,.20f));
                Lamp->SetAttenuationRadius(5900.f);
                Lamp->SetInnerConeAngle(10.f);
                Lamp->SetOuterConeAngle(28.f);
                Lamp->SetCastShadows(false);
                Lamp->SetVisibility(false);
                Lamp->RegisterComponent();
                Watch->Floods.Add(Lamp);
            }
        Registry->Watch=Watch;
    }
}

FString ANightWatch::SiteError(FVector Location,bool Laser) const
{
    if (Location.ContainsNaN() || FMath::Abs(Location.Z)>30 || Location.X < -10600 ||
        Location.X>6400 || FMath::Abs(Location.Y)>3780) return TEXT("Choose level ground inside the farm or gate apron");
    if (Battery.Num()>=WatchRules::Limit) return TEXT("Eight units deployed  /  Pack one first");
    if (FMath::Abs(Location.X-Gate.X)<1900 && FMath::Abs(Location.Y-Gate.Y)<310)
        return TEXT("Keep the gate lane clear");
    FVector Base=Location;
    if (!WatchRules::Floor(GetWorld(),Base) || FMath::Abs(Base.Z-Location.Z)>15 ||
        GetWorld()->OverlapBlockingTestByChannel(Base+FVector(0,0,93),FQuat::Identity,
            ECC_Pawn,FCollisionShape::MakeBox(FVector(62,62,86)))) return TEXT("Clear a flat 1.25 m pad");
    for (AWatchGun* Gun:Battery)
        if (IsValid(Gun) && FVector::DistSquared2D(Location,Gun->GetActorLocation())<200.*200.)
            return TEXT("Leave 2 m between mounts");
    auto* Depot=WatchRules::Stock(GetWorld());
    if (!Depot || Depot->GetQuantity("Wood")<AWatchGun::Cost(Laser)) return TEXT("Not enough timber");
    return {};
}

bool ANightWatch::Deploy(FVector Location,bool Laser)
{
    if (bBusy || !SiteError(Location,Laser).IsEmpty()) return false;
    TGuardValue<bool> InTransaction(bBusy,true);
    if (!WatchRules::Floor(GetWorld(),Location)) return false;
    auto* Gun=GetWorld()->SpawnActor<AWatchGun>(Location,FRotator(0,Sign<0?180:0,0));
    if (!Gun) return false;
    Gun->Assemble(Laser,false);
    Battery.Add(Gun);
    const int32 Cost=AWatchGun::Cost(Laser);
    auto* Depot=WatchRules::Stock(GetWorld());
    if (!Depot || Depot->GetQuantity("Wood")<Cost || Depot->RemoveResource("Wood",Cost)!=Cost)
    {
        Battery.RemoveSingleSwap(Gun);
        Gun->Destroy();
        return false;
    }
    return true;
}

bool ANightWatch::Pack(AWatchGun* Gun)
{
    if (bBusy || !IsValid(Gun) || !Battery.Contains(Gun)) return false;
    TGuardValue<bool> InTransaction(bBusy,true);
    auto* Depot=WatchRules::Stock(GetWorld());
    const int32 Cost=AWatchGun::Cost(Gun->IsLaser());
    if (!Depot || Depot->GetFreeCapacity()<Cost || Depot->AddResource("Wood",Cost)!=Cost) return false;
    Battery.RemoveSingleSwap(Gun);
    Gun->Destroy();
    return true;
}

bool ANightWatch::Restore()
{
    auto* Depot=WatchRules::Stock(GetWorld());
    if (bBusy || !Depot || Integrity>=100 || Depot->GetQuantity("Wood")<2) return false;
    TGuardValue<bool> InTransaction(bBusy,true);
    if (Depot->RemoveResource("Wood",2)!=2) return false;
    Integrity=100;
    return true;
}

int32 ANightWatch::GetRaiders() const
{
    int32 Live=0;
    for (const auto& Ref:Horde) if (IsValid(Ref) && !Ref->IsDead()) ++Live;
    return Live;
}
void ANightWatch::Notice(const FString& Text)
{
    if (auto* PC=Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController()); PC && PC->Terminal)
        PC->Terminal->Notify(Text);
}

FString ANightWatch::Status() const
{
    const auto* State=GetWorld()->GetGameState<AFarmSeason>();
    if (!State) return {};
    const TCHAR* Name=Sign<0?TEXT("SOUTH GATE"):TEXT("NORTH GATE");
    if (bRaid) return FString::Printf(TEXT("%s   %d%%    /    WAVE %d / 3    /    %d incoming    /    %d guns"),
        Name,FMath::CeilToInt(Integrity),Wave,GetRaiders()+Pending,Battery.Num());
    if (State->Minute>=1140 && State->Minute<1200)
        return FString::Printf(TEXT("%s    /    Horde at 20:00    /    T   Deploy sentries"),Name);
    if (Integrity<100 && (State->Minute>=1200 || State->Minute<360))
        return FString::Printf(TEXT("%s    %d%%    /    Build   Repair gate"),Name,FMath::CeilToInt(Integrity));
    return {};
}

bool ANightWatch::PrepareMeshes(int32 Kind)
{
    constexpr int32 Count=ACityInfected::JointCount;
    const int32 Base=Kind*Count;
    if (Batches.Num()<Base+Count)
    {
        Batches.SetNum(Base+Count);
        Poses.SetNum(Base+Count);
    }
    if (Batches[Base+Count-1]) return true;
    for (int32 I=0;I<Count;++I)
    {
        if (Batches[Base+I]) continue;
        auto* Mesh=ACityInfected::RaidMesh(Kind,I);
        if (!Mesh) return false;
        auto* Group=NewObject<UInstancedStaticMeshComponent>(this);
        Group->SetupAttachment(GetRootComponent());
        Group->SetMobility(EComponentMobility::Movable);
        Group->SetCanEverAffectNavigation(false);
        Group->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Group->SetGenerateOverlapEvents(false);
        Group->SetCastShadow(I<2); // silhouette shadows, not ten shadow casters per body
        Group->SetStaticMesh(Mesh);
        Group->RegisterComponent();
        Batches[Base+I]=Group;
    }
    return true;
}

void ANightWatch::UpdateMeshes(bool Show)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(NightWatch_Draw);
    for (USpotLightComponent* Lamp:Floods) Lamp->SetVisibility(Show && !Horde.IsEmpty());
    for (auto& Buffer:Poses) Buffer.Reset();
    if (Show)
        for (ACityInfected* Enemy:Horde)
            Enemy->Pose(Poses.GetData()+Enemy->Kind*ACityInfected::JointCount);
    for (int32 I=0;I<Batches.Num();++I)
    {
        auto* Group=Batches[I].Get();
        if (!Group) continue;
        const auto& Buffer=Poses[I];
        if (Buffer.IsEmpty())
        {
            if (Group->GetInstanceCount()) Group->ClearInstances();
            continue;
        }
        while (Group->GetInstanceCount()>Buffer.Num()) Group->RemoveInstance(Group->GetInstanceCount()-1);
        for (int32 J=Group->GetInstanceCount();J<Buffer.Num();++J)
            Group->AddInstance(Buffer[J],true);
        Group->BatchUpdateInstancesTransforms(0,Buffer,true,true,true);
    }
}

bool ANightWatch::SpawnRaider()
{
    const auto* City=ACityInfectedDirector::Find(GetWorld());
    if (!City || (City->Library && !City->Library->HasLoadCompleted())) return false;
    const int32 Kind=Wave>1 && Pending%(Wave==2?12:7)==1 ? 3 : RaidRandom.FRand()<.23f?1:0;
    if (!PrepareMeshes(Kind)) return false;
    // Interleave the highway with two perpendicular service roads, leaving
    // room for vehicles on the apron. Probe the actual layout, including any
    // parked vehicles. Skip blocked slots rather than stacking replacements.
    const FVector Up(0,0,121);
    for (int32 Try=0;Try<10;++Try)
    {
        const int32 Seat=Slot++%220;
        const int32 File=Seat%11;
        const int32 Row=Seat/11;
        // Stagger each approach both along and across the road. Use the
        // spacing rejection below to leave irregular pockets between groups.
        const float Depth=Row*182.f+RaidRandom.FRandRange(-118,118);
        const bool Flank=File>=7;
        const double Side=File%2?1.:-1.;
        const double X=Flank ? 1550.+((File-7)/2)*133.+RaidRandom.FRandRange(-58,58) : 2150.+Depth;
        const double Y=Flank ? Side*(1390.+Depth) : (File-3)*108.+RaidRandom.FRandRange(-82,82);
        FVector Site=Gate+FVector(Sign*X,Y,0);
        if (!WatchRules::Floor(GetWorld(),Site)) continue;
        const FVector Lane=Gate+FVector(Sign*(Flank?X:300.),Flank?Side*394.:FMath::Clamp(Y,-244.,244.),0);
        if (GetWorld()->SweepTestByChannel(Site+Up,Lane+Up,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(39,103))) continue;
        if (Horde.ContainsByPredicate([Site](const ACityInfected* A){
            return IsValid(A) && !A->IsDead() && FVector::DistSquared2D(A->GetActorLocation(),Site)<78.*78.;
        })) continue;
        auto* Enemy=GetWorld()->SpawnActor<ACityInfected>(Site,(Lane-Site).GetSafeNormal2D().Rotation());
        if (!Enemy) continue;
        Enemy->bRaider=true;
        if (!Enemy->Configure(Kind,RaidRandom)) { Enemy->Destroy(); return false; }
        Enemy->GateOffset=Flank?Side*RaidRandom.FRandRange(155,240):FMath::Clamp(Y*.52+RaidRandom.FRandRange(-130,130),-240.,240.);
        Enemy->MarchRate=RaidRandom.FRandRange(.82f,1.16f);
        Horde.Add(Enemy);
        ++Arrivals;
        return true;
    }
    return false;
}

void ANightWatch::StepRaid(ACityInfected& Enemy,float Dt,AFarmPlayerController* PC)
{
    using Mode=ACityInfected::EMode;
    Enemy.Elapsed+=Dt;
    Enemy.Timer=FMath::Max(0.f,Enemy.Timer-Dt);
    Enemy.Flinch=FMath::Max(0.f,Enemy.Flinch-Dt);
    if (Enemy.IsDead()) return;
    Enemy.RaidAge+=Dt;
    const FVector Here=Enemy.GetActorLocation();
    const FVector Aim=Gate+FVector(Sign*110,Enemy.GateOffset,0);
    APawn* Player=PC->GetPawn();
    const bool Nearby=Player && FVector::DistSquared(Here,Player->GetActorLocation())<210.*210. &&
        PC->Exploring() && !PC->IsDriving() && !PC->IsJetpackActive() &&
        !PC->IsIncapacitated() && !(PC->Terminal && PC->Terminal->Modal()) && Enemy.Sees(Player);
    const bool Close=FVector::DistSquared2D(Here,Aim)<175.*175.;
    const bool Heavy=Enemy.Kind==3;
    Enemy.Speed=0;
    if (Enemy.Mode==Mode::Windup)
    {
        if (Enemy.Timer<=0)
        {
            if (Enemy.LockedAim.Z>0)
            {
                if (Nearby) Enemy.Strike(PC);
            }
            else if (Close)
            {
                ++Enemy.AttackCount;
                Integrity=FMath::Max(0.f,Integrity-(Heavy ? 8.f : 3.f));
            }
            Enemy.Enter(Mode::Recover,Heavy?2.2f:1.55f);
        }
    }
    else if (Enemy.Mode!=Mode::Recover || Enemy.Timer<=0)
    {
        if (Nearby || Close)
        {
            Enemy.LockedAim=Nearby ? Player->GetActorLocation() : Aim;
            Enemy.SetActorRotation((Enemy.LockedAim-Here).GetSafeNormal2D().Rotation());
            Enemy.Enter(Mode::Windup,Heavy?1.25f:Enemy.Kind==1?.43f:.7f);
        }
        else
        {
            const double Offset=Here.Y-Gate.Y;
            const FVector Corner=Gate+FVector(Sign*1430,FMath::Clamp(Offset,-380.,380.),0);
            const FVector AimPoint=FMath::Abs(Offset)>460. ? Corner : Aim;
            FVector Advance=(AimPoint-Here).GetSafeNormal2D();
            // A small independent sway breaks parallel lines on the long
            // approach. Settle into a direct charge inside the gate apron.
            if (FMath::Abs(Here.X-Gate.X)>1700. && FMath::Abs(Offset)<395.)
                Advance.Y+=.16*FMath::Sin(Enemy.Elapsed*1.92f);
            const FIntPoint Cell=WatchRules::Cell(Here);
            for (int32 X=-1;X<=1;++X)
                for (int32 Y=-1;Y<=1;++Y)
                {
                    const int32* Start=CellHeads.Find(Cell+FIntPoint(X,Y));
                    for (int32 J=Start?*Start:INDEX_NONE;J!=INDEX_NONE;J=Horde[J]->NextInCell)
                    {
                        const auto* Other=Horde[J].Get();
                        if (Other==&Enemy) continue;
                        const FVector Diff=Here-Other->GetActorLocation();
                        const double Dist=Diff.Size2D();
                        if (Dist<98.) Advance+=Diff.GetSafeNormal2D()*((98.-Dist)/34.);
                    }
                }
            Enemy.Mode=Mode::Pursue;
            const float March=(Heavy?127.f:Enemy.Kind==1?238.f:134.f)*Enemy.MarchRate;
            const FVector Dir=Advance.GetClampedToMaxSize2D(1.);
            if (Dir.SizeSquared2D()>.015 && Enemy.MoveAlong(Dir,March*Dt,Dir.Rotation()))
                Enemy.Speed=March*Dir.Size2D();
        }
    }
    Enemy.Stride+=Enemy.Speed*Dt*.042f;
}

void ANightWatch::Disperse()
{
    for (ACityInfected* A:Horde) if (IsValid(A)) A->Destroy();
    Horde.Reset();
    UpdateMeshes(false);
    CellHeads.Reset();
    MarchTime=0;
    Pending=0;
    bRaid=false;
}
void ANightWatch::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* State=GetWorld()->GetGameState<AFarmSeason>();
    auto* PC=Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController());
    if (!State || !PC || !State->Result.IsNone()) return;
    const int32 Minute=State->Minute;
    const int32 ThisNight=State->Day-(Minute<360?1:0);
    // Keep the midnight wave in the same night even when the calendar rolls over.
    if (Minute>=360 && Minute<1200)
    {
        if (bRaid || Horde.Num()) Disperse();
        if (!Battery.IsEmpty())
        {
            const auto* City=ACityInfectedDirector::Find(GetWorld());
            for (AWatchGun* Gun:Battery) if (IsValid(Gun)) Gun->Track(DeltaSeconds,City?City->Residents:Horde);
        }
        return;
    }
    if (ThisNight<1) return;
    if (Night!=ThisNight)
    {
        Disperse();
        Night=ThisNight;
        Wave=0;
        Arrivals=0;
        Peak=0;
        Integrity=FMath::Max(Integrity,60.f);
    }
    const int32 Due=Minute<360 ? 3 : Minute<1320 ? 1 : 2;
    if (Wave<Due && !bRaid)
    {
        Wave=Due;
        Pending=WatchRules::Strength[Wave-1];
        Slot=Peak=0;
        RaidRandom.Initialize(391*Night+Wave);
        // A failed defence costs money once per wave. An emergency shutter
        // buys time for the next attack without granting a full free repair.
        if (Integrity<=0) Integrity=35.f;
        Interval=0;
        bRaid=true;
        Notice(FString::Printf(TEXT("Night watch   /   Wave %d   /   %d infected"),Wave,Pending));
    }
    const float Dt=FMath::Min(.15f,DeltaSeconds/FMath::Max(.01f,UGameplayStatics::GetGlobalTimeDilation(this)));
    TRACE_CPUPROFILER_EVENT_SCOPE(NightWatch_Raid);
    if (Pending>0 && (Interval-=Dt)<=0)
    {
        for (int32 I=0;I<8 && Pending>0;++I)
        {
            if (!SpawnRaider()) break;
            --Pending;
        }
        Interval=.06f;
        Peak=FMath::Max(Peak,GetRaiders());
    }
    // Remote players still need a live gate, sentries and hittable enemies.
    // Only skip the render work and lower the cadence of the march.
    FVector Eye;
    FRotator View;
    PC->GetPlayerViewPoint(Eye,View);
    const double Range=FVector::DistSquared(Eye,Gate);
    const bool VisibleRange=Range<22000.*22000.;
    MarchTime+=Dt;
    if (MarchTime>=(Range<8600.*8600.? .032f : .098f))
    {
        const float MarchDt=MarchTime;
        MarchTime=0;
        CellHeads.Reset();
        // Only link the living after swap-removals. Reverse iteration can
        // otherwise leave stale indices pointing past the end of the array.
        for (int32 I=Horde.Num()-1;I>=0;--I)
        {
            auto* A=Horde[I].Get();
            if (!IsValid(A) || (A->IsDead() && A->Timer<=0) || A->RaidAge>=68.f)
            {
                if (IsValid(A)) { if (A->IsDead()) ++Kills; A->Destroy(); }
                Horde.RemoveAtSwap(I);
            }
        }
        for (int32 I=0;I<Horde.Num();++I)
        {
            auto* A=Horde[I].Get();
            if (A->IsDead()) continue;
            int32& First=CellHeads.FindOrAdd(WatchRules::Cell(A->GetActorLocation()),INDEX_NONE);
            A->NextInCell=First;
            First=I;
        }
        for (ACityInfected* Enemy:Horde) StepRaid(*Enemy,MarchDt,PC);
        if (bRaid) UpdateMeshes(VisibleRange);
    }
    if (!Battery.IsEmpty())
    {
        TArray<TObjectPtr<ACityInfected>> Targets=Horde;
        if (const auto* City=ACityInfectedDirector::Find(GetWorld())) Targets.Append(City->Residents);
        for (AWatchGun* Gun:Battery) if (IsValid(Gun)) Gun->Track(Dt,Targets);
    }
    if (!bRaid) return;
    if (Integrity<=0)
    {
        Disperse();
        auto* Bank=PC->GetPlayerState<AFarmLedger>();
        const int32 Loss=Bank ? FMath::Min(65,Bank->GetBalance()) : 0;
        if (Loss) Bank->TrySpend(Loss);
        Notice(FString::Printf(TEXT("Gate breached   /   Emergency seal   /   -%d funds"),Loss));
    }
    else if (Pending==0 && Horde.IsEmpty())
    {
        bRaid=false;
        Notice(FString::Printf(TEXT("Gate held   /   Wave %d cleared"),Wave));
    }
}
