#include "EclipseWarden.h"

#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

AEclipseWarden::AEclipseWarden()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Arena")));

    // Bind-pose origins from ArtSource/Caldera/Warden/layout.json, already mirrored to UE.
    auto Mesh = [this](FName Part, USceneComponent* Parent, const FVector& Pivot)
    {
        auto* Piece = CreateDefaultSubobject<UStaticMeshComponent>(Part);
        Piece->SetupAttachment(Parent);
        Piece->SetRelativeLocation(Pivot);
        Piece->SetCollisionProfileName(TEXT("NoCollision"));
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCanEverAffectNavigation(false);
        return Piece;
    };
    Body = Mesh(TEXT("Body"), RootComponent, FVector(0., 0., 450.));
    // The torso can be targeted, while the animated wings and the passage below
    // remain open to characters and vehicles. The basin owns the damage window.
    auto* Core = CreateDefaultSubobject<USphereComponent>(TEXT("Core"));
    Core->SetupAttachment(Body);
    Core->SetRelativeLocation(FVector(47., 0., 0.));
    Core->InitSphereRadius(108.f);
    Core->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Core->SetCollisionResponseToAllChannels(ECR_Ignore);
    Core->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    Core->SetGenerateOverlapEvents(false);
    Core->SetCanEverAffectNavigation(false);
    Eye = Mesh(TEXT("Eye"), Body, FVector(130., 0., 0.));
    Ray = Mesh(TEXT("Ray"), RootComponent, FVector::ZeroVector);
    Ray->SetCastShadow(false);
    Ray->SetVisibility(false);
    for (int Side : {-1, 1})
    {
        Forewings.Add(Mesh(Side < 0 ? TEXT("ForeL") : TEXT("ForeR"), Body, FVector(26., 65.*Side, 18.)));
        Hindwings.Add(Mesh(Side < 0 ? TEXT("HindL") : TEXT("HindR"), Body, FVector(-42., 65.*Side, -7.)));
        Claws.Add(Mesh(Side < 0 ? TEXT("ClawL") : TEXT("ClawR"), Body, FVector(64., 56.*Side, -30.)));
    }
    Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Corona"));
    Glow->SetupAttachment(Eye);
    Glow->SetRelativeLocation(FVector(51., 0., 0.));
    Glow->SetIntensityUnits(ELightUnits::Candelas);
    Glow->SetAttenuationRadius(650.f);
    Glow->SetSourceRadius(21.f);
    Glow->SetLightColor(FLinearColor(1.f, .29f, .065f));
    Glow->SetCastShadows(false);
    Glow->SetIntensity(18.f);
}

void AEclipseWarden::BeginPlay()
{
    Super::BeginPlay();
    TInlineComponentArray<UStaticMeshComponent*> Parts(this);
    for (UStaticMeshComponent* Piece : Parts)
    {
        const FString Name = TEXT("SM_Warden_") + Piece->GetName();
        const FString Path = TEXT("/Game/0_/Warehouse/Greyline/Caldera/") + Name + TEXT(".") + Name;
        Piece->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *Path));
    }
}

void AEclipseWarden::SetPhase(int32 Remaining, bool bCharging, FVector Target)
{
    if (!Seals) return;
    if (Remaining < Seals) Pulse = 1.f;
    Seals = FMath::Clamp(Remaining, 0, 3);
    if (!Seals) SetActorEnableCollision(false);
    bAiming = Seals > 0 && bCharging;
    if (bAiming) AimPoint = Target;
    else Ray->SetVisibility(false);
}

void AEclipseWarden::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Seals)
    {
        Vanish += DeltaSeconds / 1.5f;
        if (Vanish >= 1.f)
        {
            Destroy();
            return;
        }
    }

    Age += DeltaSeconds;
    Charge = FMath::FInterpConstantTo(Charge, bAiming ? 1.f : 0.f, DeltaSeconds, bAiming ? 1.5f : 4.f);
    Pulse = FMath::Max(0.f, Pulse - DeltaSeconds * 2.f);
    Beat += DeltaSeconds * (3.7f + (3 - Seals) * .7f + Charge * 2.1f);
    const float Collapse = Vanish * Vanish;
    const float Scale = 1.f - Collapse;
    const float Recoil = FMath::Sin(PI * Pulse);
    const float Hover = 450.f + 15.f * FMath::Sin(Age * 2.f) + 38.f * Charge + 45.f * Recoil;
    const FVector LocalAim = GetActorTransform().InverseTransformPosition(AimPoint);
    const float Yaw = static_cast<float>(Body->GetRelativeRotation().Yaw);
    const float Facing = bAiming && LocalAim.SizeSquared2D() > 1.
        ? FMath::FixedTurn(Yaw, static_cast<float>(LocalAim.Rotation().Yaw), DeltaSeconds * 230.f) : Yaw;
    Body->SetRelativeLocationAndRotation(FVector(0., 0., Hover + 265.f * Collapse),
        FRotator(-2.f - 3.f * Charge + 6.f * Recoil, Facing + 260.f * Vanish * DeltaSeconds, 0.));
    Body->SetRelativeScale3D(FVector(Scale));
    for (int32 i = 0; i < 2; ++i)
    {
        const float Side = i == 0 ? -1.f : 1.f;
        const float Lift = 3.f + FMath::Sin(Beat) * 12.f + 17.f * Charge + 51.f * Vanish;
        const float Trail = 5.f + FMath::Sin(Beat - .91f) * 9.f + 4.f * Charge + 37.f * Vanish;
        Forewings[i]->SetRelativeRotation(FRotator(0.f, Side * (9.f * Charge + 30.f * Vanish), -Side * Lift));
        Hindwings[i]->SetRelativeRotation(FRotator(0.f, Side * (6.f * Charge + 18.f * Vanish), -Side * Trail));
        Claws[i]->SetRelativeRotation(FRotator(5.f * FMath::Sin(Beat * .5f) + 27.f * Charge,
            Side * (5.f + 22.f * Charge - 12.f * Vanish), 0.f));
    }

    const float Flicker = .5f + .5f * FMath::Sin(Age * 23.f);
    const float Dilation = 1.f + .28f * Charge + .1f * Recoil;
    Eye->SetRelativeScale3D(FVector(Dilation, Dilation, Dilation));
    Glow->SetIntensity(Scale * (18.f + Charge * (134.f + 53.f * Flicker) + Recoil * 240.f + 450.f * Vanish));
    if (bAiming)
    {
        const FVector Origin = Eye->GetComponentTransform().TransformPosition(FVector(26., 0., 0.));
        const FVector Path = AimPoint - Origin;
        const float Width = .55f + Charge * (1.f + .45f * Flicker);
        Ray->SetWorldLocationAndRotation(Origin, Path.Rotation());
        Ray->SetWorldScale3D(FVector(Path.Size() / 100., Width, Width));
        Ray->SetVisibility(!Path.IsNearlyZero());
    }
}
