#include "EclipseFoundry.h"

#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

AEclipseFoundry::AEclipseFoundry()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Footing")));

    // Keep the blocking hull fixed when the claws rise and the torso recoils.
    auto* Hull = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Hull"));
    Hull->SetupAttachment(RootComponent);
    Hull->SetRelativeLocation(FVector(0., 0., 193.));
    Hull->InitCapsuleSize(198.f, 246.f);
    Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Hull->SetCollisionResponseToAllChannels(ECR_Ignore);
    Hull->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
    Hull->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
    Hull->SetGenerateOverlapEvents(false);
    Hull->SetCanEverAffectNavigation(false);

    // Bind pivots follow ArtSource/Caldera/Foundry/layout.json in Unreal cm.
    auto Part = [this](FName Name, USceneComponent* Parent, FVector Offset)
    {
        auto* Mesh = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Mesh->SetupAttachment(Parent);
        Mesh->SetRelativeLocation(Offset);
        Mesh->SetCollisionProfileName(TEXT("NoCollision"));
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        return Mesh;
    };
    Body = Part(TEXT("Body"), RootComponent, FVector(0., 0., 245.));
    auto* Stance = CreateDefaultSubobject<USceneComponent>(TEXT("Stance"));
    Stance->SetupAttachment(Body);
    Stance->SetRelativeLocation(FVector(0., 0., 3.5));
    Heart = Part(TEXT("Heart"), Body, FVector(204., 0., 0.));
    Plume = Part(TEXT("Plume"), Body, FVector(-97., 0., 391.));
    Plume->SetCastShadow(false);
    auto* Core = CreateDefaultSubobject<USphereComponent>(TEXT("Core"));
    Core->SetupAttachment(Body);
    Core->SetRelativeLocation(FVector(160., 0., 0.));
    Core->InitSphereRadius(112.f);
    Core->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Core->SetCollisionResponseToAllChannels(ECR_Ignore);
    Core->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    Core->SetGenerateOverlapEvents(false);
    Core->SetCanEverAffectNavigation(false);
    for (int32 Side : {-1, 1})
    {
        const bool bLeft = Side < 0;
        auto* Arm = Part(bLeft ? TEXT("GripL") : TEXT("GripR"), Body, FVector(94., 141.*Side, -15.));
        Pincers.Add(Arm);
        Jaws.Add(Part(bLeft ? TEXT("JawL") : TEXT("JawR"), Arm, FVector(184., 163.*Side, 9.)));
        Legs.Add(Part(bLeft ? TEXT("ForeL") : TEXT("ForeR"), Stance, FVector(59., 152.*Side, -42.)));
        Legs.Add(Part(bLeft ? TEXT("MidL") : TEXT("MidR"), Stance, FVector(-46., 154.*Side, -49.)));
        Legs.Add(Part(bLeft ? TEXT("RearL") : TEXT("RearR"), Stance, FVector(-139., 124.*Side, -54.)));
    }
    Hearth = CreateDefaultSubobject<UPointLightComponent>(TEXT("Hearth"));
    Hearth->SetupAttachment(Heart);
    Hearth->SetRelativeLocation(FVector(37., 0., 0.));
    Hearth->SetIntensityUnits(ELightUnits::Candelas);
    Hearth->SetSourceRadius(34.f);
    Hearth->SetAttenuationRadius(685.f);
    Hearth->SetLightColor(FLinearColor(1.f, .133f, .019f));
    Hearth->SetCastShadows(false);
    Hearth->SetIntensity(31.f);
}

void AEclipseFoundry::BeginPlay()
{
    Super::BeginPlay();
    TInlineComponentArray<UStaticMeshComponent*> Pieces(this);
    for (UStaticMeshComponent* Piece : Pieces)
    {
        const FString Name = TEXT("SM_Foundry_") + Piece->GetName();
        const FString Path = TEXT("/Game/0_/Warehouse/Greyline/Caldera/") + Name + TEXT(".") + Name;
        Piece->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *Path));
    }
}

void AEclipseFoundry::SetPhase(int32 Remaining, bool bCharging, FVector Target)
{
    if (!Plates) return;
    if (Remaining < Plates) Recoil = 1.f;
    if (bWindingUp && !bCharging && Remaining > 0)
    {
        Impact = 1.f;
    }
    Plates = FMath::Max(0, Remaining);
    bWindingUp = bCharging && Plates > 0;
    if (bWindingUp) AimPoint = Target;
    if (!Plates)
    {
        SetActorEnableCollision(false);
        Plume->SetVisibility(false);
    }
}

void AEclipseFoundry::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    Clock += DeltaSeconds;
    if (!Plates)
    {
        Collapse += DeltaSeconds / 1.65f;
        if (Collapse >= 1.f)
        {
            Destroy();
            return;
        }
    }

    const FVector Local = GetActorTransform().InverseTransformPosition(AimPoint);
    if (bWindingUp && Local.SizeSquared2D() > 1.)
    {
        Facing = FMath::FixedTurn(Facing, static_cast<float>(Local.Rotation().Yaw), 194.f * DeltaSeconds);
    }
    Windup = FMath::FInterpConstantTo(Windup, bWindingUp ? 1.f : 0.f, DeltaSeconds, bWindingUp ? 1.35f : 12.f);
    Impact = FMath::Max(0.f, Impact - DeltaSeconds * 1.72f);
    Recoil = FMath::Max(0.f, Recoil - DeltaSeconds * 2.55f);
    const float Kick = FMath::Sin(PI * Recoil);
    const float Strike = FMath::SmoothStep(0.f, .67f, Impact) * (1.f - Windup);
    const float Sink = Collapse * Collapse;
    const float Scale = 1.f - Sink;
    // Arrest the breathing stroke as the striker reaches the floor.
    const float Breath = FMath::Sin(2.85f * Clock) * (1.f - Strike);
    const float Lift = 2.f * Breath - Strike * 9.f;
    const float TorsoPitch = 4.f * Kick - 2.f * Strike;
    Body->SetRelativeLocationAndRotation(FVector(0., 0., 245.f * Scale + Lift - 48.f * Collapse),
        FRotator(TorsoPitch - 21.f * Collapse, Facing, 12.f * Sink));
    Body->SetRelativeScale3D(FVector(Scale));
    // Level all six hips in body space. Retain heading and the death collapse,
    // but don't drive the hind feet through the deck when the head recoils.
    const FQuat Level = FRotator(-TorsoPitch, 0., 0.).Quaternion();
    Legs[0]->GetAttachParent()->SetRelativeLocationAndRotation(
        Level.RotateVector(FVector(0., 0., 3.5 - Lift)), Level);
    for (int32 i = 0; i < 2; ++i)
    {
        const float Side = i ? 1.f : -1.f;
        // The hammer arm on the right opens higher and closes against the ground.
        const float Raise = Windup * (i ? 61.f : 36.f);
        const float Down = Strike * (i ? 15.3f : 21.f);
        Pincers[i]->SetRelativeRotation(FRotator(Raise - Down + 9.f * Kick + Breath - 26.f * Collapse,
            Side * (Windup * 11.f + Kick * 7.f - Collapse * 23.f), -Side * Windup * 14.f));
        Jaws[i]->SetRelativeRotation(FRotator(3.f * Breath + Windup * 16.f - Strike * 19.f, 0.f, 0.f));
    }
    for (int32 i = 0; i < Legs.Num(); ++i)
    {
        const float Side = i < 3 ? -1.f : 1.f;
        const float Step = FMath::Sin(Clock * 3.1f + i * 2.3f);
        Legs[i]->SetRelativeRotation(FRotator(0.f, Side * (Step + Windup * 4.f - Collapse * 17.f),
            Side * Sink * 47.f));
    }
    const float Flicker = .5f + .5f * FMath::Sin(Clock * 24.f);
    Heart->SetRelativeScale3D(FVector(1.f + Windup * .19f + Kick * .11f));
    Plume->SetRelativeScale3D(FVector(1., 1., .34f + Flicker * .3f + Windup * 1.7f + Strike));
    Plume->SetRelativeRotation(FRotator(0.f, Clock * 106.f, 0.f));
    Hearth->SetIntensity(Scale * (31.f + 176.f * Windup + 52.f * Flicker + 300.f * Strike + 245.f * Kick));
}
