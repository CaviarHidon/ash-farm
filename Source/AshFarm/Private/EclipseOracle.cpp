#include "EclipseOracle.h"

#include "Components/PointLightComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"

AEclipseOracle::AEclipseOracle()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Arena")));
    auto Mesh = [this](FName Part, USceneComponent* Parent, FVector Pivot = FVector::ZeroVector)
    {
        auto* Piece = CreateDefaultSubobject<UStaticMeshComponent>(Part);
        Piece->SetupAttachment(Parent);
        Piece->SetRelativeLocation(Pivot);
        Piece->SetCollisionProfileName(TEXT("NoCollision"));
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCanEverAffectNavigation(false);
        return Piece;
    };

    Bell = Mesh(TEXT("Bell"),RootComponent,FVector(0.,0.,845.));
    Lens = Mesh(TEXT("Lens"),Bell);
    Lower = Mesh(TEXT("Lower"),Bell,FVector(0.,0.,-173.));
    Meridian = Mesh(TEXT("Outer"),Bell);
    Equator = Mesh(TEXT("Inner"),Bell);
    Beam = Mesh(TEXT("Beam"),RootComponent);
    Beam->SetVisibility(false);
    Beam->SetCastShadow(false);
    for (int32 i=0; i<8; ++i)
    {
        const FName Part(*FString::Printf(TEXT("Stream%d"),i));
        const double Angle = (i+.5)*UE_TWO_PI/8.;
        auto* Arm = Mesh(Part,Lower,FVector(145.*FMath::Cos(Angle),145.*FMath::Sin(Angle),21.));
        Arm->SetRelativeScale3D(FVector(1.,1.,i%2 ? .65 : .79));
        Arm->SetRelativeRotation(FRotator(0.,(i+.5)*45.,0.));
        Filaments.Add(Arm);
    }

    auto* Core = CreateDefaultSubobject<USphereComponent>(TEXT("Core"));
    Core->SetupAttachment(Lens);
    Core->InitSphereRadius(117.f);
    Core->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Core->SetCollisionResponseToAllChannels(ECR_Ignore);
    Core->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Core->SetGenerateOverlapEvents(false);
    Core->SetCanEverAffectNavigation(false);

    Beacon = CreateDefaultSubobject<UPointLightComponent>(TEXT("Beacon"));
    Beacon->SetupAttachment(Lens);
    Beacon->SetRelativeLocation(FVector(144.,0.,0.));
    Beacon->SetIntensityUnits(ELightUnits::Candelas);
    Beacon->SetSourceRadius(26.f);
    Beacon->SetAttenuationRadius(1150.f);
    Beacon->SetLightColor(FLinearColor(.07f,.65f,1.f));
    Beacon->SetCastShadows(false);
    Beacon->SetIntensity(70.f);
}

void AEclipseOracle::BeginPlay()
{
    Super::BeginPlay();
    auto Load = [](const TCHAR* Part)
    {
        const FString Path = FString::Printf(
            TEXT("/Game/0_/Warehouse/Greyline/Caldera/SM_Oracle_%s.SM_Oracle_%s"),Part,Part);
        return LoadObject<UStaticMesh>(nullptr,*Path);
    };
    Bell->SetStaticMesh(Load(TEXT("Bell")));
    Lens->SetStaticMesh(Load(TEXT("Lens")));
    Lower->SetStaticMesh(Load(TEXT("Lower")));
    Meridian->SetStaticMesh(Load(TEXT("Outer")));
    Equator->SetStaticMesh(Load(TEXT("Inner")));
    Beam->SetStaticMesh(Load(TEXT("Beam")));
    auto* ArmMesh = Load(TEXT("Stream"));
    for (auto& Arm : Filaments) Arm->SetStaticMesh(ArmMesh);
    Calm = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/0_/Warehouse/Greyline/Materials/M_aether.M_aether"));
    Flare = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/0_/Warehouse/Greyline/Materials/M_fault_amber.M_fault_amber"));
}

void AEclipseOracle::SetPhase(int32 Remaining, bool bCharging, FVector Target)
{
    if (!Seals) return;
    if (Remaining < Seals) Recoil = 1.f;
    Seals = FMath::Clamp(Remaining,0,3);
    if (!Seals) SetActorEnableCollision(false);
    Aim = Target;
    const bool bNewFocus = Seals && bCharging;
    if (bNewFocus==bFocusing) return;
    bFocusing = bNewFocus;
    if (!bFocusing) Beam->SetVisibility(false);

    // Only swap the emissive inlay. The bronze dividers and dark iris keep their contrast.
    UMaterialInterface* Inlay = bFocusing ? Flare.Get() : Calm.Get();
    if (Inlay)
    {
        Lens->SetMaterialByName(TEXT("aether"),Inlay);
        Meridian->SetMaterialByName(TEXT("aether"),Inlay);
        Lower->SetMaterialByName(TEXT("aether"),Inlay);
    }
}

void AEclipseOracle::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Seals)
    {
        Dissolve += DeltaSeconds / 1.5f;
        if (Dissolve>=1.f)
        {
            Destroy();
            return;
        }
    }

    Age += DeltaSeconds;
    Charge = FMath::FInterpConstantTo(Charge,bFocusing ? 1.f : 0.f,DeltaSeconds,bFocusing ? 1.3f : 3.f);
    Recoil = FMath::Max(0.f,Recoil-2.25f*DeltaSeconds);
    Spin += DeltaSeconds*(16.f + (3-Seals)*6.f + 58.f*Charge + 145.f*Dissolve);

    const float Shock = FMath::Sin(Recoil*UE_PI);
    const float Collapse = Dissolve*Dissolve;
    const float Elevation = 845.f + 17.f*FMath::Sin(1.58f*Age) + 37.f*Shock + 131.f*Collapse;
    Bell->SetRelativeLocationAndRotation(FVector(0.,0.,Elevation),FRotator(0.,Spin*.23f,0.));
    Bell->SetRelativeScale3D(FVector(1.f-Collapse));
    Lower->SetRelativeLocationAndRotation(FVector(0.,0.,-173.-13.*Charge+6.*FMath::Sin(Age*2.1f)),
        FRotator(0.,-Spin*.45f,0.));

    // Counter-rotating instrument rings level out as the sight locks.
    const float Tilt = 1.f-.82f*Charge;
    Meridian->SetRelativeRotation(FRotator(11.*Tilt,Spin,-12.*Tilt));
    Equator->SetRelativeRotation(FRotator(-9.*Tilt,-1.23*Spin,14.*Tilt));
    Meridian->SetRelativeScale3D(FVector(1.f+.074f*Shock+.24f*Dissolve));
    for (int32 i=0; i<Filaments.Num(); ++i)
    {
        const float Phase = Age*2.f+i*.7854f;
        Filaments[i]->SetRelativeRotation(FRotator(5.*FMath::Sin(Phase)+11.*Charge+7.*Shock,
            45.*(i+.5)+7.*FMath::Cos(Phase),8.*FMath::Sin(Phase-.9f)));
    }

    // Track the visitor between casts. During a cast keep the announced world point fixed.
    FVector LookAt = Aim;
    if (!bFocusing)
    {
        FRotator View;
        if (const auto* PC = GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(LookAt,View);
    }
    const FVector ToTarget = LookAt-Bell->GetComponentLocation();
    const FRotator Sight = FMath::RInterpConstantTo(Lens->GetComponentRotation(),
        ToTarget.Rotation(),DeltaSeconds,bFocusing ? 330.f : 170.f);
    Lens->SetWorldRotation(Sight);
    Lens->SetRelativeLocation(Lens->GetRelativeRotation().Vector()*(18.+38.*Charge));
    Lens->SetRelativeScale3D(FVector(1.+.075*Charge-.09*Shock));

    const float Spark = .5f+.5f*FMath::Sin(21.f*Age);
    Beacon->SetIntensity((1.f-Collapse)*(70.f+Charge*(390.f+120.f*Spark)+540.f*Shock));
    Beacon->SetLightColor(FMath::Lerp(FLinearColor(.07f,.65f,1.f),FLinearColor(1.f,.18f,.04f),Charge));
    if (bFocusing)
    {
        const FVector Start = Lens->GetComponentTransform().TransformPosition(FVector(120.,0.,0.));
        const FVector Path = Aim-Start;
        const double Width = .8+Charge*(1.9+Spark*.5);
        Beam->SetWorldLocationAndRotation(Start,Path.Rotation());
        Beam->SetWorldScale3D(FVector(Path.Size()*.01,Width,Width));
        Beam->SetVisibility(!Path.IsNearlyZero());
    }
}
