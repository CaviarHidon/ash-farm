#include "BasinAnimal.h"

#include "Algo/BinarySearch.h"
#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FarmDisaster.h"
#include "FarmPlayerController.h"
#include "FarmSeason.h"
#include "GameFramework/Pawn.h"

namespace Basin
{
    struct FJoint { FName Species; FName Key; FVector Pivot; };
    // The Blender exporter writes the exact same joint origins as the local FBX meshes.
    const FJoint Rig[] = {
#define PART(Kind,Key,X,Y,Z) {TEXT(#Kind), TEXT(#Key), FVector(X,Y,Z)},
#include "FaunaRig.inl"
#undef PART
    };

    FName Parent(FName Key, const TMap<FName,FVector>& Joints)
    {
        if (Key == "Body") return NAME_None;
        if (Key == "EarL" || Key == "EarR") return "Head";
        if (Key == "Head" && Joints.Contains("Neck")) return "Neck";
        if (Key == "FLL") return "FL";
        if (Key == "FRL") return "FR";
        if (Key == "BLL") return "BL";
        if (Key == "BRL") return "BR";
        return "Body";
    }

    bool Ground(UWorld* World, FVector& P)
    {
        FHitResult Hit;
        const FVector Up(0,0,65);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(FaunaGround),false);
        if (!World->LineTraceSingleByObjectType(Hit,P+Up,P-Up,
            FCollisionObjectQueryParams(ECC_WorldStatic),Query) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < .71)
            return false;
        P.Z = Hit.ImpactPoint.Z + 1.0;
        return true;
    }

    FString ActionName(FName Key)
    {
        static const TMap<FName,FString> Names = {
            {"Watch",TEXT("警戒")},{"Graze",TEXT("采食")},{"Feed",TEXT("收集草籽")},
            {"Herd",TEXT("结群巡行")},{"Trail",TEXT("追踪跳鼠")},{"Sniff",TEXT("嗅探")},
            {"Gather",TEXT("出洞觅食")},{"Cache",TEXT("运籽归巢")},{"Return",TEXT("返回栖地")},
            {"Flee",TEXT("受惊撤离")},{"Retreat",TEXT("紧急避灾")},{"Rest",TEXT("休息")},
            {"Hunker",TEXT("伏低避沙")},{"Shelter",TEXT("避开辐射")},{"Cover",TEXT("躲避酸雨")}
        };
        return Names.FindRef(Key);
    }
}

ABasinAnimal::ABasinAnimal()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("GroundContact")));
    SetActorEnableCollision(false);
    bFindCameraComponentWhenViewTarget = false;
}

TArray<ABasinAnimal*> ABasinAnimal::Census(UWorld* World)
{
    TArray<ABasinAnimal*> Herd;
    for (TActorIterator<ABasinAnimal> It(World); It; ++It)
        if (!It->IsActorBeingDestroyed() && It->Number > 0) Herd.Add(*It);
    Herd.Sort([](const ABasinAnimal& A,const ABasinAnimal& B) { return A.Number < B.Number; });
    return Herd;
}

void ABasinAnimal::Populate(UWorld* World)
{
    if (!World || !Census(World).IsEmpty()) return;
    TArray<ABasinAnimal*> Group;
    auto Spawn = [&](FName Kind,int32 Id,const TArray<FVector>& Route,float Start,float Scale)
    {
        auto* Animal = World->SpawnActor<ABasinAnimal>();
        if (!Animal) return;
        if (!Animal->Settle(Kind,Id,Route,Start,Scale))
        {
            UE_LOG(LogTemp,Warning,TEXT("Fauna: missing geometry or obstructed habitat for %s %d"),*Kind.ToString(),Id);
            Animal->Destroy();
            return;
        }
        Group.Add(Animal);
    };

    // Trails run from cover to a wild food patch. The fox approaches the same
    // patch through the opening in the north windbreak, from the opposite side.
    Spawn("Ram",1,{{-501,-3320,-6},{-502,-3030,0},{-505,-2770,0},{-501,-2480,0}},.71f,1.f);
    Spawn("Ram",2,{{-739,-3410,-8},{-726,-3140,0},{-742,-2830,0},{-745,-2600,0}},.48f,.81f);
    Spawn("Jerboa",3,{{1070,362,0},{1215,290,-8},{1330,193,-20},{1500,45,-18}},.76f,1.f);
    Spawn("Jerboa",4,{{1080,142,0},{1210,87,-11},{1320,15,-20},{1405,-90,-20}},.16f,.88f);
    Spawn("Fox",5,{{2220,-104,42},{1980,-104,25},{1740,-104,14},{1590,-28,-9}},0.f,1.f);
    for (auto* A : Group)
        for (auto* B : Group)
            if (A != B) A->Neighbours.Add(B);
    UE_LOG(LogTemp,Display,TEXT("Fauna: %d animals settled in Main"),Group.Num());
}

UStaticMeshComponent* ABasinAnimal::Mesh(const FString& Asset, USceneComponent* Parent, FVector Offset)
{
    const FString PathName = TEXT("/Game/0_/Fauna/SM_") + Asset;
    UStaticMesh* Model = LoadObject<UStaticMesh>(nullptr,*PathName);
    if (!Model) return nullptr;
    auto* Part = NewObject<UStaticMeshComponent>(this);
    Part->SetMobility(EComponentMobility::Movable);
    Part->SetStaticMesh(Model);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetCollisionResponseToAllChannels(ECR_Ignore);
    Part->SetGenerateOverlapEvents(false);
    Part->SetCanEverAffectNavigation(false);
    if (Parent) Part->SetupAttachment(Parent);
    Part->SetRelativeLocation(Offset);
    Part->RegisterComponent();
    return Part;
}

bool ABasinAnimal::CreateRig()
{
    for (const auto& Joint : Basin::Rig)
        if (Joint.Species == Life.Species) Joints.Add(Joint.Key,Joint.Pivot);
    if (!Joints.Contains("Body")) return false;
    // Resolve parent links without depending on the order of the exported parts.
    while (Parts.Num() != Joints.Num())
    {
        const int32 Before = Parts.Num();
        for (const auto& Joint : Joints)
        {
            if (Parts.Contains(Joint.Key)) continue;
            const FName Parent = Basin::Parent(Joint.Key,Joints);
            if (!Parent.IsNone() && !Parts.Contains(Parent)) continue;
            const auto Name = Life.Species.ToString() + TEXT("_") + Joint.Key.ToString();
            auto* Component = Mesh(Name,Parent.IsNone() ? GetRootComponent() : Parts[Parent].Get(),
                Joint.Value - Joints.FindRef(Parent));
            if (!Component) return false;
            Parts.Add(Joint.Key,Component);
        }
        if (Before == Parts.Num()) return false;
    }
    Parts["Body"]->SetRelativeScale3D(FVector(SizeFactor));
    return true;
}

bool ABasinAnimal::Settle(FName Kind, int32 Id, const TArray<FVector>& Trail, float Start, float Size)
{
    Life.Species = Kind;
    Number = Id;
    SizeFactor = Size;
    Time = .81f * Id;
    Life.Forage = Kind == "Fox" ? 0 : 4;
    Life.Rest = Kind == "Fox" ? 5.f : 0.f;
    // Sample once. In particular, never bind a ground animal to an overhead
    // bridge or billboards, nor generate a NavMesh across the entire basin.
    for (int32 I=1; I<Trail.Num(); ++I)
    {
        const int32 N = FMath::CeilToInt(FVector::Dist2D(Trail[I-1],Trail[I])/20.);
        for (int32 J=I==1 ? 0 : 1; J<=N; ++J)
        {
            FVector P = FMath::Lerp(Trail[I-1],Trail[I],double(J)/N);
            if (!Basin::Ground(GetWorld(),P) || (!Path.IsEmpty() && FMath::Abs(P.Z-Path.Last().Z)>20.))
            {
                UE_LOG(LogTemp,Warning,TEXT("Fauna: bad terrain sample %s"),*P.ToString());
                return false;
            }
            if (!Path.IsEmpty()) Length += FVector::Dist2D(Path.Last(),P);
            Path.Add(P);
            Marks.Add(Length);
        }
    }
    if (Length < 100.f || !CreateRig()) return false;
    Distance = Start*Length;
    const FVector Travel = (Path.Last()-Path[0]).GetSafeNormal2D();
    Heading = Facing = Travel.Rotation().Yaw;
    LensYaw = Heading + (Kind == "Ram" ? -78.f : Kind=="Fox" ? 66.f : -64.f);
    SetActorLocationAndRotation(Point(Distance),FRotator(0,Facing,0));
    if (Kind != "Ram") HabitatProp("Den",Path[0]-Travel*(Kind=="Fox"?97:51),Kind=="Fox"?1.35f:.74f);
    if (Kind != "Fox") HabitatProp("Grass",Path.Last()+Travel*(Kind=="Ram"?111:40)*SizeFactor,Kind=="Ram"?1.55f:.80f);
    if (Kind == "Jerboa")
    {
        FVector Site = Path[0]+Travel.RotateAngleAxis(-95.f,FVector::UpVector)*65;
        if (Basin::Ground(GetWorld(),Site))
        {
            Sprout = Mesh("Grass",nullptr,Site-FVector(0,0,2));
            if (Sprout) Sprout->SetVisibility(false);
        }
    }
    Pose(0.f);
    return true;
}

void ABasinAnimal::HabitatProp(const FString& Asset, FVector Position, float Scale)
{
    if (!Basin::Ground(GetWorld(),Position)) return;
    auto* Prop = Mesh(Asset,nullptr,Position-FVector(0,0,2));
    if (!Prop) return;
    Prop->SetWorldRotation(FRotator(0,Heading,0));
    Prop->SetWorldScale3D(FVector(Scale));
    if (Asset == TEXT("Grass")) WildGrass = Prop;
}

FVector ABasinAnimal::Point(float Along) const
{
    const int32 I = FMath::Clamp(Algo::LowerBound(Marks,Along),1,Marks.Num()-1);
    const float Alpha = FMath::Clamp((Along - Marks[I-1]) / (Marks[I] - Marks[I-1]),0.f,1.f);
    return FMath::Lerp(Path[I-1],Path[I],Alpha);
}

void ABasinAnimal::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* Season = GetWorld()->GetGameState<AFarmSeason>();
    if (!Season || !Season->Result.IsNone() || Path.Num()<2 || DeltaSeconds<=0.f) return;
    Basin::FSenses Seen;
    Seen.Minute = Season->Minute;
    Seen.Day = Season->Day;
    if (auto* Hazard = GetWorld()->GetSubsystem<UFarmDisasterSubsystem>())
        Seen.Hazard = Hazard->GetActiveType();
    auto* PC = Cast<AFarmPlayerController>(GetWorld()->GetFirstPlayerController());
    const APawn* Visitor = PC && PC->Exploring() ? PC->GetPawn() : nullptr;
    const bool bRam = Life.Species == "Ram";
    auto NearVisitor = [&](const AActor* Animal)
    {
        return Visitor && FVector::Dist2D(Visitor->GetActorLocation(),Animal->GetActorLocation()) <
            (bRam ? 540.f : Life.Species == "Fox" ? 400.f : 265.f);
    };
    Seen.bDisturbed = NearVisitor(this);
    for (auto Weak : Neighbours)
    {
        const auto* Other = Weak.Get();
        if (!Other) continue;
        if (bRam && Other->Life.Species=="Ram" && NearVisitor(Other)) Seen.bDisturbed = true;
        if (Other->Life.Species=="Jerboa" && Other->Distance > 85.f) Seen.bPreyOutside = true;
        if (Life.Species=="Jerboa" && Other->Life.Species=="Fox" &&
            FVector::Dist2D(GetActorLocation(),Other->GetActorLocation()) < 320.f) Seen.bDisturbed = true;
    }
    // Substep after frame hitches and at 4x speed. A trip cannot complete twice on one arrival.
    float Remaining = DeltaSeconds;
    while (Remaining > 0.f)
    {
        const float Dt = FMath::Min(.05f,Remaining);
        const float Speed = Life.Decide(Seen,Dt,AtRefuge(),Length-Distance < .1f);
        MoveAlong(Dt,Speed);
        Remaining -= Dt;
    }
    if (WildGrass)
    {
        const float Growth = (bRam ? 1.55f : .80f)*SizeFactor*(.32f+.17f*Life.Forage);
        WildGrass->SetWorldScale3D(FVector(Growth));
    }
    if (Sprout && Life.Cached > 0)
    {
        Sprout->SetVisibility(true);
        Sprout->SetWorldScale3D(FVector(FMath::Min(.85f,.24f*Life.Cached)));
    }
    Pose(DeltaSeconds);
}

void ABasinAnimal::MoveAlong(float Dt, float Speed)
{
    const float Old = Distance;
    const float Ahead = FMath::Clamp(Distance+Speed*Dt,0.f,Length);
    if (FMath::Abs(Ahead-Distance) > KINDA_SMALL_NUMBER)
    {
        const FVector Goal = Point(Ahead);
        const FVector Direction = Goal - GetActorLocation();
        Heading = Direction.Rotation().Yaw;
        Facing = FMath::FixedTurn(Facing,Heading,Dt*(Life.Species=="Ram"?170.f:320.f));
        // Turn first. Avoid skating backwards while a startled animal pivots.
        if (FMath::Abs(FMath::FindDeltaAngleDegrees(Facing,Heading)) < 33.f)
        {
            Distance = Ahead;
            const FVector Across = Point(Distance+38.f)-Point(Distance-38.f);
            const float Grade = Across.Rotation().Pitch * FMath::Sign(Speed);
            PitchOnSlope = FMath::FInterpTo(PitchOnSlope,Grade,Dt,12.f);
            SetActorLocation(Goal);
        }
    }
    else if (AtRefuge())
    {
        // Face out from the den to watch the clearing after a retreat.
        const FVector Outward=(Point(55.f)-Path[0]);
        Facing=FMath::FixedTurn(Facing,float(Outward.Rotation().Yaw),Dt*147.f);
        const double Dot=FVector::DotProduct(Outward.GetSafeNormal2D(),FRotator(0,Facing,0).Vector());
        PitchOnSlope=FMath::FInterpTo(PitchOnSlope,float(Outward.Rotation().Pitch*Dot),Dt,12.f);
    }
    Time += Dt;
    const float Stride = (Life.Species=="Ram" ? 150.f : Life.Species=="Fox" ? 106.f : 64.f)*SizeFactor;
    Cycle = FMath::Fmod(Cycle + FMath::Abs(Old-Distance)/Stride,1.f);
    Gait = FMath::FInterpTo(Gait,Old==Distance ? 0.f : 1.f,Dt,14.f);
    const bool bLower = Life.Action == "Graze" || Life.Action == "Feed" || Life.Action == "Sniff";
    Feeding = FMath::FInterpTo(Feeding,bLower ? 1.f : 0.f,Dt,4.5f);
    const bool bDown = Life.Action=="Rest" || Life.Action=="Hunker" || Life.Action=="Shelter" || Life.Action=="Cover";
    Crouch = FMath::FInterpTo(Crouch,bDown ? 1.f : 0.f,Dt,3.f);
}

void ABasinAnimal::Pose(float DeltaSeconds)
{
    const bool Ram = Life.Species=="Ram";
    const bool Mouse = Life.Species=="Jerboa";
    const float Phase = UE_TWO_PI*Cycle;
    const float Sway = FMath::Sin(Phase);
    const float Breath = FMath::Sin(Time*(Ram?2.7f:4.6f));
    // A single ballistic arc per two-footed bound. Feet tuck and extend on the same beat.
    const float Hop = Mouse ? Gait*4.f*Cycle*(1.f-Cycle) : 0.f;
    SetActorRotation(FRotator(PitchOnSlope,Facing,0));
    const auto Turn = [&](FName Key,float Pitch,float Yaw=0.f,float Roll=0.f)
    {
        if (auto* Part=Parts.Find(Key)) (*Part)->SetRelativeRotation(FRotator(Pitch,Yaw,Roll));
    };
    const float Scan = (1.f-Gait)*(1.f-Feeding)*(1.f-Crouch);
    Turn("Neck",-Feeding*55.f-Crouch*22.f+Breath*1.7f);
    Turn("Head",Breath*2.f-Feeding*(Ram?12.f:Mouse?31.f:23.f)-Crouch*14.f
        +Scan*(3.f+3.f*FMath::Sin(Time*1.6f)),Scan*22.f*FMath::Sin(Time*.97f),4.f*Scan*Breath);
    Turn("EarL",3.f*Breath,6.f*Breath,8.f*Breath+Crouch*24.f);
    Turn("EarR",-3.f*Breath,-5.f*Breath,-11.f*FMath::Sin(4.f*Time)-Crouch*24.f);
    Turn("Tail",Mouse ? -6.f*Hop : 5.f*Breath-5.f*Gait,
         (Ram?9.f:18.f)*FMath::Sin(Time*1.7f)+9.f*Gait*Sway);
    static const FName Upper[]={"FL","FR","BL","BR"};
    static const FName Lower[]={"FLL","FRL","BLL","BRL"};
    float Lowest = MAX_flt;
    for (int32 I=0; I<4; ++I)
    {
        const bool Front=I<2;
        if (Mouse)
        {
            Turn(Upper[I],Front ? Feeding*24.f+Breath*7.f-Hop*15.f : -Hop*23.f);
            continue;
        }
        // Diagonal pairs take turns. Flex the second segment only in the swing phase.
        const float Sign = (I==0 || I==3) ? 1.f : -1.f;
        const float Wave = Sign*Sway;
        const float Swing = FMath::Max(0.f,Sign*FMath::Cos(Phase));
        const float Bend = (Front ? -1.f : 1.f) * (Swing*Gait*32.f+Crouch*16.f);
        const float HipAngle = Gait*Wave*(Ram ? 19.f : 26.f)-.48f*Bend;
        Turn(Upper[I],HipAngle);
        Turn(Lower[I],Bend);
        // Solve the vertical root offset from the four articulated paws. Both ends
        // of the sole matter: the toe may touch down before the heel.
        const FVector Hip = Joints[Upper[I]], Knee = Joints[Lower[I]];
        const FVector NewKnee = Hip + FRotator(HipAngle,0,0).RotateVector(Knee-Hip);
        const float PadX = Ram ? (Front ? 57.f : -54.f) : (Front ? 27.f : -26.f);
        for (float Side : {-1.f,1.f})
        {
            const FVector Sole(PadX+Side*(Ram?8.f:5.f),Knee.Y,0);
            const FVector Paw=NewKnee+FRotator(HipAngle+Bend,0,0).RotateVector(Sole-Knee);
            Lowest=FMath::Min(Lowest,float(Paw.Z));
        }
    }
    const float Height = Mouse ? Hop*17.f : -Lowest;
    Parts["Body"]->SetRelativeLocation(FVector(0,0,SizeFactor*Height));
}

FString ABasinAnimal::NamePlate() const
{
    const TCHAR* Kind = Life.Species=="Fox" ? TEXT("烬耳狐") : Life.Species=="Ram" ? TEXT("星脊岩羊") : TEXT("灯尾跳鼠");
    return FString::Printf(TEXT("%s   /   %02d"),Kind,Number);
}

FString ABasinAnimal::StatusText() const
{
    const auto* Clock = GetWorld()->GetGameState<AFarmSeason>();
    return FString::Printf(TEXT("%02d:%02d    %s    ·    %s"),Clock?Clock->Minute/60:0,Clock?Clock->Minute%60:0,
        Life.Species=="Ram" ? TEXT("西侧缓坡") : TEXT("北门干沟"), *Basin::ActionName(Life.Action));
}

FString ABasinAnimal::Account() const
{
    if (Life.Species=="Ram") return TEXT("晨昏结群采食。一只察觉脚步，两只都会撤离。");
    if (Life.Species=="Fox") return TEXT("入夜循迹。跳鼠退回洞口后，狐会放弃追踪。");
    return TEXT("夜间采集荒草籽，近狐时逃回洞口。藏籽处会萌芽。");
}

bool ABasinAnimal::Record()
{
    if (Journal.Contains(Life.Action)) return false;
    Journal.Add(Life.Action);
    return true;
}

FString ABasinAnimal::Notes() const
{
    const FString Last = Journal.IsEmpty()? TEXT("尚无记录") : TEXT("上次记录  ")+Basin::ActionName(Journal.Last());
    const FString Seeds = Life.Species=="Jerboa" ? FString::Printf(TEXT("   /   藏籽 %d"),Life.Cached) : FString();
    return FString::Printf(TEXT("本局已见 %d 种行为    ·    %s%s"),Journal.Num(),*Last,*Seeds);
}

void ABasinAnimal::BecomeViewTarget(APlayerController* PC)
{
    Super::BecomeViewTarget(PC);
    // A local observation lamp lifts the near-side fur against the sunrise.
    // Only the one animal being observed needs the lamp and its contact shadows.
    if (!Fill)
    {
        Fill=NewObject<UPointLightComponent>(this);
        Fill->SetMobility(EComponentMobility::Movable);
        Fill->SetCastShadows(true);
        Fill->SetIntensityUnits(ELightUnits::Candelas);
        Fill->SetLightColor(FLinearColor(.71f,.86f,1.f));
        Fill->SetVolumetricScatteringIntensity(0.f);
        Fill->RegisterComponent();
    }
    Fill->SetVisibility(true);
}

void ABasinAnimal::EndViewTarget(APlayerController* PC)
{
    if (Fill) Fill->SetVisibility(false);
    bOtherBank=false;
    Super::EndViewTarget(PC);
}

void ABasinAnimal::CalcCamera(float DeltaTime,FMinimalViewInfo& OutResult)
{
    const bool Ram = Life.Species=="Ram";
    const bool Fox = Life.Species=="Fox";
    const float Scale = (Ram ? 1.f : Fox ? .59f : .32f)*SizeFactor;
    const FVector Focus=GetActorLocation()+FVector(0,0,Scale*(Ram?88:83));
    const FVector Offset=FRotator(0,LensYaw+(bOtherBank?180.f:0.f),0).Vector()*455.f*Scale+FVector(0,0,Scale*64.f);
    FVector Eye=Focus+Offset;
    // A fixed bank of the gully keeps a crossing animal in profile during a U-turn.
    // Raise the lens if a rock or windbreak occludes that line of sight.
    FHitResult Hit;
    for (int32 I=0; I<4; ++I)
    {
        if (!GetWorld()->LineTraceSingleByChannel(Hit,Focus,Eye,ECC_Visibility)) break;
        Eye=Focus+Offset.RotateAngleAxis((I%2==0 ? 1.f : -1.f)*(I+1)*46.f,FVector::UpVector)+FVector(0,0,Scale*42.f);
    }
    OutResult.Location=Eye;
    OutResult.Rotation=(Focus-Eye).Rotation();
    OutResult.FOV=60.f;
    OutResult.PostProcessBlendWeight=1.f;
    OutResult.PostProcessSettings.bOverride_MotionBlurAmount=true;
    OutResult.PostProcessSettings.MotionBlurAmount=.08f;
    if (Fill)
    {
        const FVector OffsetLight=(Eye-Focus).GetSafeNormal2D().RotateAngleAxis(-23.f,FVector::UpVector);
        Fill->SetWorldLocation(Focus+(OffsetLight*251.f+FVector(0,0,177))*Scale);
        Fill->SetIntensity(32.f*Scale*Scale);
        Fill->SetAttenuationRadius(512.f*Scale);
        Fill->SetSourceRadius(58.f*Scale);
    }
}
