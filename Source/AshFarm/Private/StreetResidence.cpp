#include "StreetResidence.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"

AStreetResidence::AStreetResidence()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = .08f;
    Facade = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Facade"));
    SetRootComponent(Facade);
    Facade->SetMobility(EComponentMobility::Static);
    Facade->SetCollisionProfileName(TEXT("NoCollision"));
    Facade->SetCanEverAffectNavigation(false);
    Facade->SetCullDistance(30000.f);
}

void AStreetResidence::BeginPlay()
{
    Super::BeginPlay();
    UpdateVisit();
}

void AStreetResidence::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    UpdateVisit();
}

void AStreetResidence::UpdateVisit()
{
    constexpr double Near = 3000., Prefetch = 3600., ReleaseAt = 3900.;
    const APawn* Player = UGameplayStatics::GetPlayerPawn(this,0);
    if (!Player || Details.IsEmpty()) { Release(); return; }
    const double D2 = FVector::DistSquared2D(Player->GetActorLocation(),
        GetActorTransform().TransformPosition(Entrance));
    if (D2 > ReleaseAt*ReleaseAt) { Release(); return; }
    // Preload a block before crossing the threshold and retain its handle
    // for a short return trip. A teleport keeps the facade until ready.
    if (!Request && D2 <= Prefetch*Prefetch)
    {
        TArray<FSoftObjectPath> Paths;
        for (const auto& Mesh : Details) Paths.AddUnique(Mesh.ToSoftObjectPath());
        Request = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
    }
    if (D2 > Near*Near) { Leave(); return; }
    if (!Visit.IsEmpty() || !Request || !Request->HasLoadCompleted()) return;
    for (const auto& Ref : Details)
    {
        if (!Ref.Get())
        {
            UE_LOG(LogTemp, Error, TEXT("Residence missing %s"), *Ref.ToString());
            Release();
            SetActorTickEnabled(false);
            return;
        }
    }
    for (const auto& Ref : Details)
    {
        auto* Mesh = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
        Mesh->SetupAttachment(Facade);
        Mesh->SetMobility(EComponentMobility::Static);
        Mesh->SetStaticMesh(Ref.Get());
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCollisionProfileName(TEXT("NoCollision"));
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->RegisterComponent();
        Visit.Add(Mesh);
    }
    for (const FResidenceLamp& Spec : Lamps)
    {
        auto* Light = NewObject<UPointLightComponent>(this, NAME_None, RF_Transient);
        Light->SetupAttachment(Facade);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeLocation(Spec.Offset);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetIntensity(Spec.Lumens);
        Light->SetAttenuationRadius(Spec.Radius);
        Light->SetSourceRadius(Spec.Radius < 200 ? 6 : 13);
        Light->bUseTemperature = true;
        Light->SetTemperature(Spec.Kelvin);
        Light->SetSpecularScale(.16f);
        Light->SetIndirectLightingIntensity(.44f);
        Light->SetVolumetricScatteringIntensity(.055f);
        Light->SetCastShadows(Spec.bShadows);
        Light->RegisterComponent();
        Visit.Add(Light);
    }
    // Visibility is local to the proxy, never propagated to its children.
    Facade->SetVisibility(false);
}

void AStreetResidence::Leave()
{
    if (Visit.IsEmpty()) return;
    Facade->SetVisibility(true);
    for (auto& Component : Visit)
        if (IsValid(Component)) Component->DestroyComponent();
    Visit.Reset();
}

void AStreetResidence::Release()
{
    Leave();
    if (Request)
    {
        Request->CancelHandle();
        Request.Reset();
    }
}

void AStreetResidence::EndPlay(const EEndPlayReason::Type Reason)
{
    Release();
    Super::EndPlay(Reason);
}
