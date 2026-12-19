#include "EclipseSentry.h"

#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

namespace CalderaPatrol
{
    constexpr const TCHAR* Assets[] = {
        TEXT("Lantern"), TEXT("LanternL"), TEXT("LanternR"),
        TEXT("Prism"), TEXT("PrismRing"), TEXT("PrismFringe"),
        TEXT("Ember"), TEXT("EmberL"), TEXT("EmberR")
    };

    UStaticMesh* Part(int32 Index)
    {
        // The district retains the assets. The weak cache never pins a previous world.
        static TWeakObjectPtr<UStaticMesh> Cache[UE_ARRAY_COUNT(Assets)];
        if (UStaticMesh* Loaded = Cache[Index].Get()) return Loaded;
        const FString Path = FString::Printf(
            TEXT("/Game/0_/Warehouse/Greyline/Caldera/SM_Sentry_%s.SM_Sentry_%s"),
            Assets[Index], Assets[Index]);
        UStaticMesh* Loaded = LoadObject<UStaticMesh>(nullptr,*Path);
        Cache[Index] = Loaded;
        return Loaded;
    }
}

AEclipseSentry::AEclipseSentry()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Flight")));
    auto Mesh = [this](FName Name, USceneComponent* Parent)
    {
        auto* Piece = CreateDefaultSubobject<UStaticMeshComponent>(Name);
        Piece->SetupAttachment(Parent);
        Piece->SetMobility(EComponentMobility::Movable);
        Piece->SetCollisionProfileName(TEXT("NoCollision"));
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetCullDistance(14000.f);
        Piece->SetCastShadow(false);
        return Piece;
    };
    Torso = Mesh(TEXT("Torso"),RootComponent);
    Fins.Add(Mesh(TEXT("FinL"),Torso));
    Fins.Add(Mesh(TEXT("FinR"),Torso));

    Core = CreateDefaultSubobject<USphereComponent>(TEXT("Core"));
    Core->SetupAttachment(RootComponent);
    Core->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Core->SetCollisionResponseToAllChannels(ECR_Ignore);
    Core->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Core->SetGenerateOverlapEvents(false);
    Core->SetCanEverAffectNavigation(false);
}

void AEclipseSentry::Preload(TArray<UStaticMesh*>& Out)
{
    for (int32 i=0; i<UE_ARRAY_COUNT(CalderaPatrol::Assets); ++i)
    {
        if (auto* Mesh = CalderaPatrol::Part(i)) Out.AddUnique(Mesh);
    }
}

void AEclipseSentry::Configure(int32 Kind)
{
    Species = FMath::Clamp(Kind,0,2);
    Torso->SetStaticMesh(CalderaPatrol::Part(3*Species));
    for (int32 i=0; i<2; ++i)
    {
        Fins[i]->SetStaticMesh(CalderaPatrol::Part(3*Species+1+i));
        const int32 Side = i ? 1 : -1;
        const FVector Hinge = Species==0 ? FVector(12.,14.*Side,5.)
            : Species==1 ? FVector(0.,0.,i ? -12. : 7.) : FVector(19.,15.*Side,9.);
        Fins[i]->SetRelativeLocation(Hinge);
        Fins[i]->SetRelativeScale3D(FVector::OneVector);
    }
    Core->SetSphereRadius(Species==1 ? 50.f : 39.f,false);
    Core->SetCollisionEnabled(Torso->GetStaticMesh() ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    Pose(0.f,0.f);
}

void AEclipseSentry::Pose(float Clock, float Alert)
{
    if (Species==INDEX_NONE) return;
    const float Threat = FMath::Clamp(Alert,0.f,1.f);
    if (Species==1)
    {
        // Bell, instrument and feeding filaments lag one another through each contraction.
        const float Pulse = FMath::Sin(3.1f*Clock);
        Torso->SetRelativeRotation(FRotator(4.f*Pulse-11.f*Threat,0.,4.f*FMath::Cos(1.7f*Clock)));
        Torso->SetRelativeScale3D(FVector(1.+Pulse*.046,1.+Pulse*.046,1.-Pulse*.087));
        Fins[0]->SetRelativeRotation(FRotator(13.+Threat*12.,Clock*43.+Threat*48.,10.*FMath::Sin(1.8f*Clock)));
        Fins[1]->SetRelativeRotation(FRotator(9.*FMath::Cos(3.1f*Clock)+11.*Threat,-Clock*18.,7.*Pulse));
        Fins[1]->SetRelativeScale3D(FVector(1.,1.,1.+.10*FMath::Sin(3.1f*Clock-.9f)));
        return;
    }

    // Moths flutter symmetrically. Bats hold the upper stroke before a rapid downbeat.
    const bool bMoth = Species==0;
    const float Beat = Clock*(bMoth ? 13.4f : 7.8f);
    const float Flap = FMath::Sin(Beat);
    const float Reach = bMoth ? Flap : .85f*Flap-.23f*FMath::Cos(2.f*Beat);
    Torso->SetRelativeScale3D(FVector::OneVector);
    Torso->SetRelativeRotation(FRotator(4.f*Flap-10.f*Threat,0.,5.f*FMath::Sin(2.2f*Clock)));
    for (int32 i=0; i<2; ++i)
    {
        const float Side = i ? 1.f : -1.f;
        const float Rise = (bMoth ? 5.f : -3.f) + Reach*(bMoth ? 27.f : 38.f) + Threat*8.f;
        Fins[i]->SetRelativeRotation(FRotator(-6.f*Flap,
            Side*(6.f*FMath::Cos(Beat)+10.f*Threat),-Side*Rise));
    }
}
