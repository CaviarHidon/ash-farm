#include "GreylineRover.h"

#include "Camera/CameraTypes.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace GreylineDrive
{
    constexpr float Wheelbase = 232.f;
    constexpr float Radius = 41.f;
    constexpr float HullHeight = 119.f;
    // Both axes of the old basin height field can grade at 49% (34.7°
    // along the diagonal). Leave a little room for the tarmac over the soil.
    constexpr double MinUp = .79863551; // cos(37°)
    const FVector Patches[] = {{116,-85,0}, {116,85,0}, {-116,-85,0}, {-116,85,0}};
    const FVector Seat(0,-36,96);
}

AGreylineRover::AGreylineRover()
{
    // Put the root on the road. The query hull clears kerbs, and the tyres
    // sample the actual road separately, including decks above other roads.
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Chassis")));
    Hull = CreateDefaultSubobject<UBoxComponent>(TEXT("Hull"));
    Hull->SetupAttachment(RootComponent);
    Hull->InitBoxExtent(FVector(182,104,83));
    Hull->SetRelativeLocation(FVector(0,0,GreylineDrive::HullHeight));
    Hull->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Hull->SetGenerateOverlapEvents(false);
    Hull->SetCanEverAffectNavigation(false);

    auto AddPart = [this](FName Name)
    {
        auto* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Part->SetupAttachment(RootComponent);
        Part->SetCollisionProfileName(TEXT("NoCollision"));
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        return Part;
    };
    Body = AddPart(TEXT("Body"));
    for (const TCHAR* Name : {TEXT("WheelFL"), TEXT("WheelFR"), TEXT("WheelRL"), TEXT("WheelRR")})
        Wheels.Add(AddPart(Name));
    for (int Side : {-1,1})
    {
        auto* Lamp = CreateDefaultSubobject<USpotLightComponent>(Side < 0 ? TEXT("LampL") : TEXT("LampR"));
        Lamp->SetupAttachment(RootComponent);
        Lamp->SetRelativeLocationAndRotation(FVector(177,Side*49,96), FRotator(-8,Side*4,0));
        Lamp->SetIntensityUnits(ELightUnits::Candelas);
        Lamp->SetIntensity(520.f);
        Lamp->SetAttenuationRadius(3100.f);
        Lamp->SetInnerConeAngle(8.f);
        Lamp->SetOuterConeAngle(31.f);
        Lamp->SetLightColor(FLinearColor(1.f,.89f,.73f));
        Lamp->SetCastShadows(false);
        Lamp->SetVisibility(false);
        Lamps.Add(Lamp);
    }
}

bool AGreylineRover::BindMeshes()
{
    auto* Shell = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/0_/Warehouse/Greyline/Rover/SM_Rover_Body.SM_Rover_Body"));
    auto* Left = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/0_/Warehouse/Greyline/Rover/SM_Rover_WheelL.SM_Rover_WheelL"));
    auto* Right = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/0_/Warehouse/Greyline/Rover/SM_Rover_WheelR.SM_Rover_WheelR"));
    if (!Shell || !Left || !Right) return false;
    Body->SetStaticMesh(Shell);
    for (int i=0; i<4; ++i) Wheels[i]->SetStaticMesh(i%2 ? Right : Left);
    return true;
}

AGreylineRover* AGreylineRover::Install(UWorld* World, bool bEstate)
{
    if (!World) return nullptr;
    for (TActorIterator<AGreylineRover> It(World); It; ++It) return *It;
    // The farmstead mill occupies the old north bay. Leave the centre path open
    // and face out through the south gate, retaining the original bay in ClassicFarm.
    FVector Point = bEstate ? FVector(-8180,135,0) : FVector(4200,450,0);
    FRotator Pose(0,bEstate ? 180. : 0.,0);
    auto* Vehicle = World->SpawnActor<AGreylineRover>(Point, Pose);
    if (!Vehicle) return nullptr;
    if (!Vehicle->BindMeshes() || !Vehicle->FitTerrain(Point, Pose, true))
    {
        UE_LOG(LogTemp, Warning, TEXT("Greyline 06: missing rover mesh or obstructed parking bay."));
        Vehicle->Destroy();
        return nullptr;
    }
    Vehicle->SetActorLocationAndRotation(Point, Pose);
    Vehicle->PoseWheels();
    return Vehicle;
}

bool AGreylineRover::CanBoard(const ACharacter* Visitor) const
{
    if (!IsValid(Visitor) || Occupied() || !Visitor->GetCharacterMovement()->IsMovingOnGround()) return false;
    const FVector From = Visitor->GetActorLocation();
    const FVector To = Hull->GetComponentLocation();
    if (FVector::DistSquared2D(From, GetActorLocation()) > FMath::Square(300.) ||
        FMath::Abs(FVector::DotProduct(From-To,GetActorUpVector()))>130.) return false;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RoverDoor), false, this);
    Query.AddIgnoredActor(Visitor);
    return !GetWorld()->SweepTestByChannel(From, To, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(30.f), Query);
}

bool AGreylineRover::Board(ACharacter* Visitor, bool bFirstPerson)
{
    if (!CanBoard(Visitor)) return false;
    BoardingPoint = Visitor->GetActorLocation();
    bWasHidden = Visitor->IsHidden();
    bHadCollision = Visitor->GetActorEnableCollision();
    Driver = Visitor;
    Visitor->GetCharacterMovement()->StopMovementImmediately();
    Visitor->GetCharacterMovement()->DisableMovement();
    Visitor->SetActorEnableCollision(false);
    Visitor->SetActorHiddenInGame(true);
    Visitor->SetActorLocation(GetActorTransform().TransformPosition(GreylineDrive::Seat), false, nullptr, ETeleportType::TeleportPhysics);
    for (auto& Light : Lamps) Light->SetVisibility(true);
    SetCabin(bFirstPerson);
    return true;
}

bool AGreylineRover::FindExit(FVector& Exit) const
{
    auto* Capsule = Driver->GetCapsuleComponent();
    const float Half = Capsule->GetScaledCapsuleHalfHeight();
    const float Radius = Capsule->GetScaledCapsuleRadius();
    const FCollisionShape Shape = FCollisionShape::MakeCapsule(Radius, Half);
    const FCollisionQueryParams Space(SCENE_QUERY_STAT(RoverStandingRoom), false, Driver.Get());
    FCollisionQueryParams Path = Space;
    Path.AddIgnoredActor(this);
    const FVector Centre = Hull->GetComponentLocation();
    const FRotator Level(0, GetActorRotation().Yaw, 0);
    const FVector Up = GetActorUpVector();
    if (Up.Z<GreylineDrive::MinUp) return false;
    for (FVector Offset : {FVector(0,-185,0), FVector(0,185,0), FVector(-110,-185,0), FVector(-110,185,0),
                           FVector(110,-185,0), FVector(110,185,0), FVector(-265,0,0), FVector(265,0,0)})
    {
        // Continue the road plane out to the door. A front exit on 04 is
        // almost a metre below the cab when facing the old basin.
        FVector Across = Level.RotateVector(Offset);
        Across.Z = -FVector::DotProduct(Up,Across) / Up.Z;
        const FVector Side = GetActorLocation() + Across;
        FHitResult Floor;
        if (!GetWorld()->LineTraceSingleByChannel(Floor, Side + FVector(0,0,56), Side - FVector(0,0,56), ECC_Pawn, Path)
            || !Driver->GetCharacterMovement()->IsWalkable(Floor)
            || Floor.GetComponent()->IsSimulatingPhysics() || Cast<APawn>(Floor.GetActor())) continue;
        // A ray alone could dismount onto a thin rail or the lip of a drop.
        bool bSupported = true;
        for (FVector Axis : {FVector::ForwardVector, -FVector::ForwardVector, FVector::RightVector, -FVector::RightVector})
        {
            const FVector Foot = Floor.ImpactPoint + Axis*(Radius*.55f);
            FHitResult Edge;
            if (!GetWorld()->LineTraceSingleByChannel(Edge,Foot+FVector(0,0,33),Foot-FVector(0,0,33),ECC_Pawn,Path)
                || !Driver->GetCharacterMovement()->IsWalkable(Edge))
            {
                bSupported = false;
                break;
            }
        }
        if (!bSupported) continue;
        // On a slope the bottom hemisphere touches the incline above its lowest point.
        const float Correction = Radius * (1.f / float(Floor.ImpactNormal.Z) - 1.f);
        const FVector Target = Floor.ImpactPoint + FVector(0,0,Half + Correction + 3.f);
        if (GetWorld()->OverlapBlockingTestByChannel(Target, FQuat::Identity, ECC_Pawn, Shape, Space)) continue;
        if (GetWorld()->SweepTestByChannel(Centre, Target, FQuat::Identity, ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius,FMath::Max(Radius,Half-22.f)), Path)) continue;
        Exit = Target;
        return true;
    }
    return false;
}

void AGreylineRover::Park()
{
    Speed = Steer = 0.f;
    PoseWheels();
    for (auto& Light : Lamps) Light->SetVisibility(false);
    SetCabin(false);
    Driver.Reset();
}

bool AGreylineRover::Dismount(bool bForce)
{
    ACharacter* Visitor = Driver.Get();
    if (!Visitor || (!bForce && FMath::Abs(Speed)>27.f)) return false;
    FVector Exit = BoardingPoint;
    if (!bForce && !FindExit(Exit)) return false;
    Visitor->SetActorLocation(Exit, false, nullptr, ETeleportType::TeleportPhysics);
    Visitor->SetActorHiddenInGame(bWasHidden);
    Visitor->SetActorEnableCollision(bHadCollision);
    Visitor->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Park();
    return true;
}

void AGreylineRover::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    Dismount(true);
    Super::EndPlay(EndPlayReason);
}

bool AGreylineRover::FitTerrain(FVector& Origin, FRotator& Pose, bool bInitial)
{
    using namespace GreylineDrive;
    FCollisionQueryParams Road(SCENE_QUERY_STAT(RoverGround), false, this);
    if (Driver.IsValid()) Road.AddIgnoredActor(Driver.Get());
    // Sample close to each tyre's previous contact, not from sky height.
    // Elevated trains, highway decks and tunnels share the same XY footprint.
    const FVector Range(0,0,bInitial ? 145 : 41);
    auto ReadRoad = [&](const FVector& Point, FHitResult& Hit)
    {
        return GetWorld()->LineTraceSingleByChannel(Hit, Point+Range, Point-Range, ECC_Pawn, Road)
            && !Hit.bStartPenetrating && Hit.ImpactNormal.Z >= .68;
    };
    FVector Patch[4];
    for (int i=0; i<4; ++i)
    {
        FVector Expected = Origin + Pose.RotateVector(Patches[i]);
        if (!bInitial) Expected.Z += Suspension[i]*GetActorUpVector().Z;
        FHitResult Hit;
        const bool bContact = ReadRoad(Expected,Hit);
        if (bContact) Patch[i] = Hit.ImpactPoint;
        if (bContact && (bInitial || Expected.Z-Hit.ImpactPoint.Z<=19.)) continue;
        // At a joint between separate FBX slabs a ray can miss both triangles
        // or touch the desert below the road. Only bridge a tyre-sized seam
        // when there is real support at the same grade on BOTH sides.
        if (!bContact && Hit.bBlockingHit) return false;
        bool bSeam = false;
        for (const FVector Offset : {FVector(6,0,0), FVector(0,6,0)})
        {
            FHitResult A,B;
            if (!ReadRoad(Expected+Offset,A) || !ReadRoad(Expected-Offset,B) ||
                FMath::Abs(A.ImpactPoint.Z-B.ImpactPoint.Z)>11.) continue;
            const FVector Average = (A.ImpactPoint+B.ImpactPoint)*.5;
            if (FMath::Abs(Expected.Z-Average.Z)>18.) continue;
            Patch[i] = Average;
            bSeam = true;
            break;
        }
        if (!bContact && !bSeam) return false;
    }

    // Fit a plane through the front/back and right/left axle midpoints. The
    // remaining diagonal height difference belongs to the suspension.
    const FVector Longitudinal = Patch[0] + Patch[1] - Patch[2] - Patch[3];
    const FVector Lateral = Patch[1] + Patch[3] - Patch[0] - Patch[2];
    const FVector Up = FVector::CrossProduct(Longitudinal, Lateral).GetSafeNormal();
    if (Up.Z < MinUp) return false;
    Origin.Z = (Patch[0].Z + Patch[1].Z + Patch[2].Z + Patch[3].Z) * .25;
    FVector Forward = FRotator(0, Pose.Yaw, 0).Vector();
    Forward.Z = -FVector::DotProduct(Forward,Up) / Up.Z;
    Pose = FRotationMatrix::MakeFromXZ(Forward, Up).Rotator();
    float Compression[4];
    float Lift = 0.f;
    for (int i=0; i<4; ++i)
    {
        // Measure perpendicular to the fitted road, so that a change in
        // pitch alone does not consume suspension travel.
        Compression[i] = float(FVector::DotProduct(Patch[i]-Origin,Up));
        if (FMath::Abs(Compression[i]) > 16.f) return false;
        Lift = FMath::Max(Lift, Compression[i] - 2.f);
    }
    // The rear deck clears the tyre by 2.5 cm. Lift the sprung body over a
    // diagonal bump while the unloaded corner extends to stay on the ground.
    Origin.Z += Lift / Up.Z;
    for (float& Offset : Compression) Offset -= Lift;

    const FCollisionShape Box = FCollisionShape::MakeBox(Hull->GetUnscaledBoxExtent());
    const FVector Centre = Origin + Up * HullHeight;
    // A sweep does not rotate its box in transit. Use the intermediate
    // attitude, then check the final corners on turning and grade changes.
    const FQuat Destination = Pose.Quaternion();
    const bool bRotate = !Destination.Equals(GetActorQuat(), 1.e-5);
    if (!bInitial)
    {
        const FQuat Orientation = bRotate ? FQuat::Slerp(GetActorQuat(), Destination, .5) : Destination;
        if (GetWorld()->SweepTestByChannel(Hull->GetComponentLocation(), Centre, Orientation, ECC_Pawn, Box, Road))
            return false;
    }
    if ((bInitial || bRotate) && GetWorld()->OverlapBlockingTestByChannel(Centre, Destination, ECC_Pawn, Box, Road))
        return false;

    for (int i=0; i<4; ++i) Suspension[i] = Compression[i];
    return true;
}

void AGreylineRover::PoseWheels()
{
    using namespace GreylineDrive;
    const float Curve = FMath::Tan(FMath::DegreesToRadians(Steer)) / Wheelbase;
    for (int i=0; i<4; ++i)
    {
        // Steer the inner tyre more sharply so both front wheels share a turning centre.
        const float TurnAngle = i<2 ? FMath::RadiansToDegrees(FMath::Atan2(Wheelbase*Curve, 1.f-float(Patches[i].Y)*Curve)) : 0.f;
        Wheels[i]->SetRelativeLocationAndRotation(Patches[i] + FVector(0,0,Radius + Suspension[i]),
            FRotator(Spin[i],TurnAngle,0));
    }
}

void AGreylineRover::Step(float Dt, float Throttle, float Turn, bool bBrake)
{
    using namespace GreylineDrive;
    const float OldSpeed = Speed;
    const float Demand = bBrake ? 0.f : Throttle * (Throttle>=0.f ? 1700.f : 580.f);
    const float Acceleration = bBrake ? 1550.f : Demand==0.f ? 220.f : Demand*Speed<0.f ? 900.f : 440.f;
    Speed = FMath::FInterpConstantTo(Speed, Demand, Dt, Acceleration);
    const float MaxAngle = FMath::Lerp(34.f, 7.f, FMath::Clamp((FMath::Abs(Speed)-350.f)/1350.f,0.f,1.f));
    Steer = FMath::FInterpConstantTo(Steer, MaxAngle*Turn, Dt, 115.f);
    const float Travel = .5f * (Speed + OldSpeed) * Dt;
    if (FMath::IsNearlyZero(Travel)) return;

    // Bicycle model about the rear axle. Turn signs reverse automatically in reverse gear.
    const float Curve = FMath::Tan(FMath::DegreesToRadians(Steer)) / Wheelbase;
    const float DeltaYaw = FMath::RadiansToDegrees(Travel * Curve);
    FRotator Pose = GetActorRotation();
    const FVector Rear = GetActorLocation() - Pose.Vector() * (Wheelbase*.5f);
    Pose.Yaw += DeltaYaw * .5;
    const FVector End = Rear + Pose.Vector() * Travel;
    Pose.Yaw += DeltaYaw * .5;
    FVector Origin = End + Pose.Vector() * (Wheelbase*.5f);
    if (!FitTerrain(Origin, Pose, false))
    {
        Speed = 0.f;
        return;
    }
    SetActorLocationAndRotation(Origin, Pose);
    for (int i=0; i<4; ++i)
    {
        const float Side = 1.f - float(Patches[i].Y) * Curve;
        const float Ratio = i<2 ? FMath::Sqrt(FMath::Square(Side) + FMath::Square(Wheelbase*Curve)) : Side;
        Spin[i] = FMath::Fmod(Spin[i] - FMath::RadiansToDegrees(Travel*Ratio / Radius), 360.f);
    }
}

void AGreylineRover::Drive(float Dt, float Throttle, float Turn, bool bBrake)
{
    if (!Occupied() || Dt<=0.f) return;
    // Fixed upper bound on travel per sweep (19 cm), even in the fast season modes.
    Dt = FMath::Min(Dt,.2f);
    const int32 Count = FMath::Max(1, FMath::CeilToInt(Dt * 90.f));
    const FTransform Before = GetActorTransform();
    const float PreviousSteer = Steer;
    for (int32 StepIndex=0; StepIndex<Count; ++StepIndex)
        Step(Dt/Count, FMath::Clamp(Throttle,-1.f,1.f), FMath::Clamp(Turn,-1.f,1.f), bBrake);
    const bool bMoved = !Before.Equals(GetActorTransform());
    if (bMoved || PreviousSteer!=Steer) PoseWheels();
    if (bMoved)
        Driver->SetActorLocation(GetActorTransform().TransformPosition(GreylineDrive::Seat), false, nullptr, ETeleportType::TeleportPhysics);

    PanHold -= Dt;
    if (PanHold<=0.f && FMath::Abs(Speed)>30.f)
    {
        LookYaw = FMath::FInterpTo(LookYaw, 0.f, Dt, 3.f);
        LookPitch = FMath::FInterpTo(LookPitch, 0.f, Dt, 3.f);
    }
}

void AGreylineRover::SetCabin(bool bEnable)
{
    bCabin = bEnable;
    LookYaw = LookPitch = PanHold = 0.f;
}

void AGreylineRover::ChangeDistance(float Delta)
{
    if (!bCabin) ChaseDistance = FMath::Clamp(ChaseDistance+Delta, 425.f, 1050.f);
}

void AGreylineRover::LookAround(float Yaw, float Pitch)
{
    if (Yaw==0.f && Pitch==0.f) return;
    LookYaw = FRotator::NormalizeAxis(LookYaw + Yaw);
    if (bCabin) LookYaw = FMath::Clamp(LookYaw,-96.f,96.f);
    LookPitch = FMath::Clamp(LookPitch+Pitch, bCabin ? -28.f : -50.f, bCabin ? 35.f : 23.f);
    PanHold = 1.3f;
}

void AGreylineRover::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{
    if (bCabin)
    {
        OutResult.Location = GetActorTransform().TransformPosition(FVector(1,-36,150));
        OutResult.Rotation = (GetActorQuat() * FRotator(-12 + LookPitch,LookYaw,0).Quaternion()).Rotator();
        OutResult.FOV = 100.f;
        return;
    }
    const FVector Focus = GetActorLocation() + FVector(0,0,130) + GetActorForwardVector()*75;
    FRotator Look(-20 + LookPitch, GetActorRotation().Yaw + LookYaw, 0);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RoverCamera), false, this);
    if (Driver.IsValid()) Query.AddIgnoredActor(Driver.Get());
    FHitResult Hit;
    auto Sweep = [&]()
    {
        const FVector Eye = Focus - Look.Vector()*ChaseDistance;
        return GetWorld()->SweepSingleByChannel(Hit, Focus, Eye, FQuat::Identity, ECC_Camera,
            FCollisionShape::MakeSphere(16.f), Query) ? Hit.Location : Eye;
    };
    FVector Camera = Sweep();
    if (FVector::DistSquared(Camera, Focus) < FMath::Square(296.))
    {
        Look.Pitch = -66.;
        Camera = Sweep();
    }
    OutResult.Location = Camera;
    OutResult.Rotation = Look;
    OutResult.FOV = 83.f;
}
