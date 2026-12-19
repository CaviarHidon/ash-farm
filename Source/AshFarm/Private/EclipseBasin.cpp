#include "EclipseBasin.h"
#include "AshFarmInventorySubsystem.h"
#include "EclipseWarden.h"
#include "EclipseFlock.h"
#include "FarmPlayerController.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"

const FVector AEclipseBasin::Origin(-73000,21000,-10500);

namespace Caldera
{
    // UE map coordinates in cm, north along +X, east along +Y. FBXs use the basin's 90 degree yaw.
    const FVector Rooms[] = {{1870,-1280,5}, {1870,1280,0}};
    const FVector Gate(-340,0,0);
    const FVector Handle(147,0,142);
    const FVector Altar(590,-375,4);
    const FVector Logs[] = {{1200,-21900,1686}, {-6600,21400,464}};
    const FVector Nests[] = {{16000,-15300,1180}, {8000,7500,212}, {-9000,-13700,95}};
    const TCHAR* const Branches[] = {TEXT("检疫站"),TEXT("观测宫"),TEXT("高炉")};
    const FVector Floor(0,0,4);
    const FLinearColor Cold(.06f,.84f,1.f);
    const FLinearColor Hot(1.f,.25f,.055f);
    constexpr float Radius = 260.f;

    FString Bearing(FVector Delta, const AFarmPlayerController* PC)
    {
        FVector Eye;
        FRotator Look;
        PC->GetPlayerViewPoint(Eye,Look);
        const double Angle = FRotator::NormalizeAxis(Delta.Rotation().Yaw - Look.Yaw);
        const TCHAR* Turn = FMath::Abs(Angle)<24 ? TEXT("前方") : FMath::Abs(Angle)>145 ? TEXT("身后")
            : Angle>0 ? TEXT("右侧") : TEXT("左侧");
        return FString::Printf(TEXT("%s %.0f m"), Turn, Delta.Size2D()*.01);
    }
}

AEclipseBasin::AEclipseBasin()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("District")));
    RootComponent->SetMobility(EComponentMobility::Static);
}

UStaticMeshComponent* AEclipseBasin::Part(const TCHAR* Name, FVector Offset, bool Solid, bool Moving, float Yaw)
{
    const FString Path=FString::Printf(TEXT("/Game/0_/Warehouse/Greyline/Caldera/SM_%s.SM_%s"),Name,Name);
    auto* Mesh=NewObject<UStaticMeshComponent>(this);
    Mesh->SetupAttachment(RootComponent);
    Mesh->SetMobility(Moving ? EComponentMobility::Movable : EComponentMobility::Static);
    Mesh->SetRelativeLocationAndRotation(Offset,FRotator(0,Yaw,0));
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*Path));
    Mesh->SetCollisionProfileName(!Solid ? TEXT("NoCollision") : Moving ? TEXT("BlockAllDynamic") : TEXT("BlockAll"));
    Mesh->SetCastShadow(Solid);
    Mesh->RegisterComponent();
    return Mesh;
}

UPointLightComponent* AEclipseBasin::Lamp(FVector Offset, FLinearColor Tint, float Radius, float Power)
{
    auto* Light=NewObject<UPointLightComponent>(this);
    Light->SetupAttachment(RootComponent);
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetRelativeLocation(Offset);
    Light->SetLightColor(Tint);
    Light->SetAttenuationRadius(Radius);
    if (Radius<850.f)
    {
        Light->SetMaxDrawDistance(8400.f);
        Light->SetMaxDistanceFadeRange(2200.f);
    }
    Light->SetIntensity(Power);
    Light->SetCastShadows(false);
    Light->RegisterComponent();
    return Light;
}

void AEclipseBasin::BeginPlay()
{
    Super::BeginPlay();
    using namespace Caldera;
    for (const TCHAR* Name : {TEXT("EclipseHall"),TEXT("RimWest"),TEXT("RimEast"),TEXT("RimSouth")})
        Part(Name,FVector::ZeroVector);
    Stars=Part(TEXT("SunWheel"),FVector(0,0,8100),false,true);
    for (int32 I=0; I<2; ++I)
    {
        Part(I==0?TEXT("TideHouse"):TEXT("FluxHouse"),Rooms[I]);
        Door[I]=Part(TEXT("SluiceDoor"),Rooms[I]+Gate,true,true);
        Wheel[I]=Part(TEXT("Valve"),Rooms[I]+Handle,false,true);
        Lights[I]=Lamp(Rooms[I]+FVector(-46,0,225),I?Hot:Cold,470,3400);
        Lamp(Rooms[I]+FVector(-451,0,215),Hot,346,1450);
        Part(TEXT("Votive"),Logs[I],true,false,I==0?0.f:180.f);
        Lamp(Logs[I]+FVector(0,0,147),Cold,360,1800);
    }
    Part(TEXT("Votive"),Altar);
    Lamp(Altar+FVector(0,0,154),Cold,425,2100);
    Heart=Lamp(FVector(0,0,430),Hot,1280,8500);
    Danger=Part(TEXT("Pulse"),Floor,false,true);
    Ward=Part(TEXT("Ward"),Floor,false,true);
    Danger->SetVisibility(false);
    Ward->SetVisibility(false);
    InstallTide();
    InstallTrials();
    InstallTerritories();
    for (const TCHAR* Name : {TEXT("MasonryNave"),TEXT("MasonryRelays"),TEXT("MasonryCourts"),
                              TEXT("RimFootings"),TEXT("RimHyphae")})
        Part(Name,FVector::ZeroVector,false)->SetCastShadow(true);
    // Side light is tied to the observation instruments and furnace mouths, not to the camera.
    Lamp(FVector(18420,9540,850+1170),Cold,1820,36500);
    Lamp(FVector(17430,8810,1320),Hot,1020,4300);
    Lamp(FVector(-12870,-14830,470+1960),Hot,1490,31800);
    Lamp(FVector(-11920,-14100,510+1960),Cold,1240,11300);
    Lamp(FVector(-440,390,584),Cold,1010,15300);
    // Prime the flock before the first crossing of Route 04, and the encounter rigs
    // without spawning the bosses. The streamable handle belongs to this world.
    TArray<FSoftObjectPath> Assets;
    auto Prime=[&](const TCHAR* Family, std::initializer_list<const TCHAR*> Keys)
    {
        for (const TCHAR* Key:Keys)
        {
            const FString Mesh=FString::Printf(TEXT("SM_%s_%s"),Family,Key);
            Assets.Emplace(TEXT("/Game/0_/Warehouse/Greyline/Caldera/")+Mesh+TEXT(".")+Mesh);
        }
    };
    Prime(TEXT("Drifter"),{TEXT("Mantle"),TEXT("Tail"),TEXT("FinL"),TEXT("FinR")});
    Prime(TEXT("Warden"),{TEXT("Body"),TEXT("ClawL"),TEXT("ClawR"),TEXT("Eye"),TEXT("ForeL"),
        TEXT("ForeR"),TEXT("HindL"),TEXT("HindR"),TEXT("Ray")});
    Prime(TEXT("Oracle"),{TEXT("Beam"),TEXT("Bell"),TEXT("Inner"),TEXT("Lens"),TEXT("Lower"),TEXT("Outer"),TEXT("Stream")});
    Prime(TEXT("Foundry"),{TEXT("Body"),TEXT("ForeL"),TEXT("ForeR"),TEXT("GripL"),TEXT("GripR"),TEXT("Heart"),
        TEXT("JawL"),TEXT("JawR"),TEXT("MidL"),TEXT("MidR"),TEXT("Plume"),TEXT("RearL"),TEXT("RearR")});
    GuardianCache=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Assets));
}

void AEclipseBasin::InstallTide()
{
    using namespace Caldera;
    for (const TCHAR* Name : {TEXT("CitadelDome"),TEXT("CitadelSpire"),TEXT("RimGrowth"),
                              TEXT("BlightBridge"),TEXT("BlightGrove")})
        Part(Name,FVector::ZeroVector);
    Part(TEXT("BlightRoots"),FVector::ZeroVector,false);
    const TCHAR* Sectors[]={TEXT("BlightNorth"),TEXT("BlightEast"),TEXT("BlightSouth")};
    const TCHAR* Shared[]={TEXT("RimVeins"),TEXT("CitadelBlight"),TEXT("BlightCore")};
    for (int32 I=0; I<3; ++I)
    {
        Region[I]=Part(Sectors[I],FVector::ZeroVector,false);
        Veins[I]=Part(Shared[I],FVector::ZeroVector,false);
        Husk[I]=Part(TEXT("BlightFrame"),Nests[I]);
        Seed[I]=Part(TEXT("BlightHeart"),Nests[I],false,true);
        NestLights[I]=Lamp(Nests[I]+FVector(0,0,208),FLinearColor(1.f,.032f,.16f),690,6000);
    }
    Flock=GetWorld()->SpawnActor<AEclipseFlock>(Origin,FRotator::ZeroRotator);
}

void AEclipseBasin::UpdateTide(float Dt)
{
    const int32 Pollution=GetPollution();
    if (Pollution!=PreviousPollution)
    {
        PreviousPollution=Pollution;
        // The checkpoint is the last conduit into Brooklyn. Closing it also turns back the flock.
        if (Flock.IsValid()) Flock->SetPollution(Isolated[0]?0:Pollution);
        for (int32 I=0; I<3; ++I)
        {
            Region[I]->SetVisibility(!Isolated[I] && Pollution>0);
            Veins[I]->SetVisibility(Pollution>0);
        }
    }
    for (int32 I=0; I<3; ++I)
    {
        if ((!Isolated[I] && Pollution>0) || Bloom[I]<=0) continue;
        Bloom[I]=FMath::Max(0.f,Bloom[I]-Dt*.72f);
        const float T=Bloom[I];
        Seed[I]->SetRelativeScale3D(FVector(.2+.8*T,.2+.8*T,.05+.95*T));
        NestLights[I]->SetIntensity(6000*T*T);
        if (T<=0) Seed[I]->SetVisibility(false);
    }
}

int32 AEclipseBasin::GetPollution() const
{
    const int32 Base=100-GetRelays()*11-(3-Seals)*26;
    return FMath::RoundToInt(Base*(1.f-.12f*GetIsolatedNests()));
}

AEclipseBasin::ESite AEclipseBasin::Nearest(const AFarmPlayerController* Player) const
{
    using namespace Caldera;
    if (!Player->GetPawn() || Player->IsDriving() || Player->IsJetpackActive() || Fighting()) return ESite::None;
    const FVector P=Player->GetPawn()->GetActorLocation()-Origin;
    // Do not interact through a closed portcullis, a chapel wall or the floor above a device.
    ESite Choice=ESite::None;
    double Best=300.;
    auto Test=[&](ESite Id, FVector At, const UStaticMeshComponent* Accept=nullptr)
    {
        const double D=FVector::Dist2D(P,At);
        if (D>=Best || FMath::Abs(P.Z-At.Z)>140.) return;
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(CalderaReach),true,Player->GetPawn());
        if (GetWorld()->LineTraceSingleByChannel(Hit,Origin+P+FVector(0,0,48),Origin+At,ECC_Visibility,Query)
            && Hit.GetComponent()!=Accept && Hit.Distance+78.f<D) return;
        Choice=Id;
        Best=D;
    };
    for (int32 I=0; I<2; ++I)
    {
        Test(I?ESite::EastDoor:ESite::WestDoor,Rooms[I]+Gate+FVector(0,0,131),Door[I]);
        Test(I?ESite::Flux:ESite::Water,Rooms[I]+Handle);
        Test(I?ESite::EastLog:ESite::WestLog,Logs[I]+FVector(0,0,115));
    }
    Test(ESite::Altar,Altar+FVector(0,0,120));
    for (int32 I=0; I<3; ++I)
    {
        const FVector At=Nests[I]+FVector(0,0,139);
        const double D=FVector::Dist2D(At,P);
        if (D<415 && FMath::Abs(P.Z-At.Z)<190)
        {
            Best=415;
            Test(I==0?ESite::NorthNest:I==1?ESite::EastNest:ESite::SouthNest,At,Husk[I]);
        }
    }
    return Choice;
}

FString AEclipseBasin::Prompt(ESite Site) const
{
    switch (Site)
    {
        case ESite::WestDoor: return Open[0]?TEXT("关闭净水闸"):TEXT("升起净水闸");
        case ESite::EastDoor: return Open[1]?TEXT("关闭供能闸"):TEXT("升起供能闸");
        case ESite::Water: return Powered[0]?TEXT("重读净水日志"):TEXT("转动手轮，接通冷却水");
        case ESite::Flux: return Powered[1]?TEXT("重读供能日志"):TEXT("转动手轮，给星轮供能");
        case ESite::WestLog: return TEXT("读取守望廊残卷");
        case ESite::EastLog: return TEXT("读取引水殿残卷");
        case ESite::NorthNest:
        case ESite::EastNest:
        case ESite::SouthNest:
        {
            const int32 I=static_cast<int32>(Site)-static_cast<int32>(ESite::NorthNest);
            return FString::Printf(TEXT("%s%s孢巢"),Isolated[I] || GetPollution()==0?TEXT("查看休眠的"):TEXT("压制"),Caldera::Branches[I]);
        }
        case ESite::Altar:
            if (Phase==EEclipsePhase::Claimed) return TEXT("回放封存记录");
            if (Phase==EEclipsePhase::Cleansed) return TEXT("回收净水 × 3");
            return GetRelays()==2 ? TEXT("唤醒冠蚀守望者") : TEXT("检查圣所封印");
        default: return {};
    }
}

void AEclipseBasin::Note(FString Text, float Seconds)
{
    Message=MoveTemp(Text);
    Remaining=Seconds;
    NextReadout=0;
}

bool AEclipseBasin::Interact(AFarmPlayerController* Player)
{
    if (!Player || !Player->GetPawn() || Player->IsDriving() || Player->IsJetpackActive()) return false;
    const FVector P=Player->GetPawn()->GetActorLocation()-Origin;
    if (Fighting())
    {
        if (Phase==EEclipsePhase::Exposed && FVector::Dist2D(P,GetCounterPoint()-Origin)<=155 && P.Z<225)
            Counter();
        return true;
    }
    if (UseTrial(P)) return true;
    const ESite Site=Nearest(Player);
    if (Site==ESite::None && UseStation(P)) return true;
    switch (Site)
    {
        case ESite::WestDoor:
        case ESite::EastDoor:
        {
            const int32 I=Site==ESite::EastDoor;
            Open[I]=!Open[I];
            Note(Open[I]?TEXT("闸门上升中   /   入内寻找手轮"):TEXT("闸门关闭中"),1.3f);
            break;
        }
        case ESite::Water:
        case ESite::Flux:
        {
            const int32 I=Site==ESite::Flux;
            Powered[I]=true;
            Lights[I]->SetLightColor(Caldera::Cold);
            Lights[I]->SetIntensity(7600);
            Note(I?TEXT("02  供能日志   /   核火熄灭后，星轮仍在转。\n井底的翅声和发电机同步了。")
                  :TEXT("01  净水日志   /   他们把最后一渠清水送往农场。\n留在这里的人，封死了回流管。"));
            break;
        }
        case ESite::WestLog:
        case ESite::EastLog:
        {
            const int32 I=Site==ESite::EastLog;
            Read[I]=true;
            Note(I?TEXT("东廊   /   向北 53 米，镜斑月蛾仍在滤池边孵化。\n守望者的翅上也有同样的眼斑。\n已译出脉冲频率   /   反击窗口延长 2 秒")
                  :TEXT("西廊   /   最后一列运种车过桥时，天亮了两次。\n向南 62 米，断脊上只剩锈翼鸢的巢。\n已译出脉冲频率   /   反击窗口延长 2 秒"),8);
            break;
        }
        case ESite::NorthNest:
        case ESite::EastNest:
        case ESite::SouthNest:
        {
            const int32 I=static_cast<int32>(Site)-static_cast<int32>(ESite::NorthNest);
            if (Isolated[I] || GetPollution()==0)
                Note(TEXT("囊体已经干瘪，外壳下听不到搏动。"));
            else
            {
                Isolated[I]=true;
                Note(I==0?TEXT("04 输送脉已切断   /   逐潮鳐开始回迁。"):
                    I==1?TEXT("东部菌林休眠   /   观测宫下方的菌脉已熄灭。"):
                         TEXT("南部菌林休眠   /   高炉的输送脉已断。"));
            }
            break;
        }
        case ESite::Altar:
            if (Phase==EEclipsePhase::Cleansed) Collect();
            else if (Phase==EEclipsePhase::Claimed) Note(TEXT("封存记录   /   入夜后，农场第一次收到了清水。"));
            else if (GetRelays()!=2) Note(TEXT("星轮停转   /   在北门外的两座闸室接通水和电。"));
            else StartFight();
            break;
        default: return false;
    }
    NextReadout=0;
    return true;
}

bool AEclipseBasin::Fighting() const
{
    return Phase==EEclipsePhase::Tracking || Phase==EEclipsePhase::Charging || Phase==EEclipsePhase::Exposed;
}

void AEclipseBasin::StartFight()
{
    Warden=GetWorld()->SpawnActor<AEclipseWarden>(Origin+Caldera::Floor,FRotator::ZeroRotator);
    if (!Warden.IsValid()) return;
    Phase=EEclipsePhase::Tracking;
    Integrity=Seals=3;
    Clock=3.5f;
    Remaining=0;
    Heart->SetIntensity(19000);
}

void AEclipseBasin::ResetFight(bool Defeat)
{
    Ward->SetVisibility(false);
    Danger->SetVisibility(false);
    if (Warden.IsValid()) Warden->Destroy();
    Warden.Reset();
    Heart->SetIntensity(8500);
    Phase=EEclipsePhase::Dormant;
    Integrity=Seals=3;
    Note(Defeat?TEXT("护盾耗尽   /   回祭台重新启动挑战"):TEXT("已脱离圣所   /   水电保留，可再次挑战"));
}

FVector AEclipseBasin::GetCounterPoint() const
{
    return Origin+FVector(-260,Seals==2?-610:610,12);
}

bool AEclipseBasin::TryWeaponHit(AActor* HitActor, APawn* Shooter)
{
    if (!Shooter || Shooter!=UGameplayStatics::GetPlayerPawn(this,0)) return false;
    const auto* PC=Cast<AFarmPlayerController>(Shooter->GetController());
    const FVector P=Shooter->GetActorLocation()-Origin;
    if (!PC || !PC->Exploring() || PC->IsDriving() || PC->IsJetpackActive()) return false;
    if (TrialShot(HitActor,P)) return true;
    if (SentryShot(HitActor,P)) return true;
    if (Phase!=EEclipsePhase::Exposed || !Warden.IsValid() || HitActor!=Warden.Get()
        || FMath::Abs(P.X)>1000 || FMath::Abs(P.Y)>1400 || P.Z>330 || P.Z<0)
        return false;
    Counter();
    return true;
}

void AEclipseBasin::Counter()
{
    Ward->SetVisibility(false);
    --Seals;
    if (Warden.IsValid()) Warden->SetPhase(Seals,false,Origin);
    if (Seals==0)
    {
        Warden.Reset(); // The guardian finishes its own departure animation.
        Phase=EEclipsePhase::Cleansed;
        Heart->SetLightColor(Caldera::Cold);
        Heart->SetIntensity(14000);
        Note(TEXT("污染源已封存   /   北门祭台有一箱净水"));
        return;
    }
    Phase=EEclipsePhase::Tracking;
    Clock=2.4f;
    Note(TEXT("反击命中   /   守望者正在重新锁定"),1.6f);
}

void AEclipseBasin::UpdateFight(const FVector& P, float Dt)
{
    using namespace Caldera;
    Clock-=Dt;
    if (Clock>0) return;
    if (Phase==EEclipsePhase::Tracking)
    {
        Phase=EEclipsePhase::Charging;
        Clock=1.55f+.25f*Seals;
        Target=FVector(P.X,P.Y,13);
        Danger->SetRelativeLocation(Target);
        Danger->SetVisibility(true);
        Warden->SetPhase(Seals,true,Origin+Target);
    }
    else if (Phase==EEclipsePhase::Charging)
    {
        Warden->SetPhase(Seals,false,Origin);
        Danger->SetVisibility(false);
        if (FVector::DistSquared2D(P,Target)<=FMath::Square(Radius))
        {
            if (--Integrity==0) { ResetFight(true); return; }
            Phase=EEclipsePhase::Tracking;
            Clock=1.9f;
            Note(TEXT("被脉冲击中   /   圈出现后立刻横移"),1.6f);
        }
        else
        {
            Phase=EEclipsePhase::Exposed;
            Clock=9.f+2.f*GetRecords()+(Enabled[0]?3.f:0.f);
            Ward->SetRelativeLocation(GetCounterPoint()-Origin);
            Ward->SetVisibility(true);
        }
    }
    else
    {
        Ward->SetVisibility(false);
        Phase=EEclipsePhase::Tracking;
        Clock=2.1f;
        Note(TEXT("错过反击   /   等待下次脉冲"),1.6f);
    }
    NextReadout=0;
}

void AEclipseBasin::Collect()
{
    auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
    // AddResource accepts partial stacks. Reserve the complete space before issuing one event.
    if (!Stock || Stock->GetFreeCapacity()<3 || !Stock->HasResource("Water"))
    {
        Note(TEXT("需要 3 格仓容   /   水箱已保留，请腾出空间再来"));
        return;
    }
    Phase=EEclipsePhase::Claimed;
    Stock->AddResource("Water",3);
    Note(TEXT("净水 × 3 已送入农场仓库   /   本季封存完成"));
}

void AEclipseBasin::MoveRelays(const FVector& P, float Dt)
{
    using namespace Caldera;
    for (int32 I=0; I<2; ++I)
    {
        const FVector Threshold=Rooms[I]+Gate;
        const FVector D=P-Threshold;
        if (!Open[I] && Lift[I]>0 && FMath::Abs(D.X)<117 && FMath::Abs(D.Y)<178 && D.Z<405)
        {
            Open[I]=true;
            Note(TEXT("安全锁已触发   /   请先离开门槛"),2);
        }
        const float Goal=Open[I]?1.f:0.f;
        if (Lift[I]!=Goal)
        {
            Lift[I]=FMath::FInterpConstantTo(Lift[I],Goal,Dt,.81f);
            Door[I]->SetRelativeLocation(Threshold+FVector(0,0,302*FMath::SmoothStep(0.f,1.f,Lift[I])));
        }
        if (Powered[I] && Turns[I]<1.f)
        {
            Turns[I]=FMath::Min(1.f,Turns[I]+Dt*.67f);
            Wheel[I]->SetRelativeRotation(FRotator(0,0,Turns[I]*495.f).Quaternion()*FRotator(0,90,0).Quaternion());
        }
    }
}

void AEclipseBasin::UpdateDisplay(AFarmPlayerController* Player, const FVector& P)
{
    using namespace Caldera;
    const bool Causeway=P.X>17000 && P.X<55200 && FMath::Abs(P.Y+16200)<2450;
    if ((!Causeway && P.Size2D()>38600) || P.Z>22300 || !Player->Exploring()) { Display.Reset(); return; }
    if (Incoming==INDEX_NONE && DescribeTrial(Player,P))
    {
        if (Remaining>0) Display+=TEXT("\n")+Message;
        return;
    }
    Display=FString::Printf(TEXT("%s      污染 %d%%"),Causeway?TEXT("04 引道    /    布鲁克林南缘"):TEXT("旧盆地    /    蚀日圣所"),GetPollution());
    if (Fighting())
    {
        Display+=FString::Printf(TEXT("\n冠蚀守望者    封印 %d / 3     护盾 %d / 3"),Seals,Integrity);
        if (Phase==EEclipsePhase::Charging)
            Display+=FString::Printf(TEXT("\n%.1f 秒   %s"),Clock,FVector::Dist2D(P,Target)<=Radius
                ? TEXT("危险！立即跑出橙圈") : TEXT("已避开，保持在圈外"));
        else if (Phase==EEclipsePhase::Exposed)
        {
            const FVector D=GetCounterPoint()-Origin-P;
            Display+=FString::Printf(TEXT("\n%.1f 秒   %s"),Clock,D.Size2D()<=155 && P.Z<225
                ? TEXT("E   反射脉冲") : *(TEXT("进入青色光环   ")+Bearing(D,Player)));
        }
        else Display+=TEXT("\n锁定中   /   等地面出现橙圈再移动");
    }
    else
    {
        const ESite Site=Nearest(Player);
        if (P.Size2D()>4500)
        {
            Display+=TEXT("\n圣所   ")+Bearing(-P,Player)+FString::Printf(TEXT("      残卷 %d / 2"),GetRecords());
            const FVector D=Logs[P.Y>0?1:0]-P;
            if (D.Size2D()<9500) Display+=TEXT("\n残卷   ")+Bearing(D,Player);
            if (GetPollution()==0) Display+=TEXT("\n污染源已封存   /   向城传播已停止");
            else
            {
                int32 NearestNest=INDEX_NONE;
                for (int32 I=0; I<3; ++I)
                    if (!Isolated[I] && (NearestNest==INDEX_NONE ||
                        FVector::DistSquared2D(P,Nests[I])<FVector::DistSquared2D(P,Nests[NearestNest]))) NearestNest=I;
                Display+=FString::Printf(TEXT("\n孢巢 %d / 3 已压制    %s"),GetIsolatedNests(),
                    Isolated[0]?TEXT("向城传播已阻断"):TEXT("菌脉正沿 04 引道北上"));
                if (NearestNest!=INDEX_NONE)
                    Display+=FString::Printf(TEXT("\n%s孢巢    %s"),Branches[NearestNest],*Bearing(Nests[NearestNest]-P,Player));
            }
        }
        else if (Phase==EEclipsePhase::Claimed)
            Display+=FString::Printf(TEXT("\n本季已净化    /    残卷 %d / 2"),GetRecords());
        else if (GetRelays()<2)
        {
            const int32 I=Powered[0] || (!Powered[1] && P.Y>0) ? 1 : 0;
            const bool Inside=FMath::Abs(P.Y-Rooms[I].Y)<370 && P.X>1530 && P.X<2190;
            Display+=FString::Printf(TEXT("\n水电 %d / 2    %s%s    %s"),GetRelays(),I?TEXT("02 供能"):TEXT("01 净水"),
                Inside?TEXT("手轮"):TEXT("闸门"),*Bearing(Rooms[I]+(Inside?Handle:Gate)-P,Player));
        }
        else Display+=TEXT("\n北门祭台   ")+Bearing(Altar-P,Player);
        if (Site!=ESite::None) Display+=TEXT("\nE    ")+Prompt(Site);
        else if (Player->IsJetpackActive() || Player->IsDriving()) Display+=TEXT("\n请步行接近机关");
        else TerritoryHint(Player,P);
    }
    if (Remaining>0) Display+=TEXT("\n")+Message;
}

void AEclipseBasin::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC=Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController());
    if (!PC || !PC->GetPawn()) return;
    const FVector P=PC->GetPawn()->GetActorLocation()-Origin;
    // Farm calendar speed must not shorten the dodge or interaction window.
    const float Dt=DeltaSeconds/FMath::Max(.001f,UGameplayStatics::GetGlobalTimeDilation(this));
    Remaining-=Dt;
    if (Fighting())
    {
        if (!Warden.IsValid() || !PC->Exploring() || PC->IsJetpackActive() || PC->IsDriving()
            || FMath::Abs(P.X)>1000 || FMath::Abs(P.Y)>1400 || P.Z>330 || P.Z<0)
            ResetFight(false);
        else UpdateFight(P,Dt);
    }
    UpdateTrials(PC,P,Dt);
    AdvancePatrols(PC,P,Dt);
    MoveRelays(P,Dt);
    UpdateTide(Dt);
    if (P.SizeSquared2D()<FMath::Square(48000.) && GetRelays()>0)
    {
        Spin=FMath::Fmod(Spin+Dt*(Fighting()?19.f:3.f*GetRelays()),360.f);
        Stars->SetRelativeRotation(FRotator(0,0,Spin).Quaternion()*FRotator(0,90,0).Quaternion());
    }
    NextReadout-=Dt;
    if (NextReadout<=0)
    {
        UpdateDisplay(PC,P);
        NextReadout=Fighting() || Courts[0].Active() || Courts[1].Active() ? .05f : .14f;
    }
}
