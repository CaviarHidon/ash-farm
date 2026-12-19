#include "GreylineMovingMesh.h"
#include "Components/StaticMeshComponent.h"

AGreylineMovingMesh::AGreylineMovingMesh()
{
    PrimaryActorTick.bCanEverTick = true;
    GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
    GetStaticMeshComponent()->SetCollisionProfileName(TEXT("NoCollision"));
    GetStaticMeshComponent()->SetCanEverAffectNavigation(false);
}

void AGreylineMovingMesh::BeginPlay()
{
    Super::BeginPlay();
    RestPose = GetActorTransform();
    SetActorTickEnabled(!LocalAxis.IsNearlyZero() && (DegreesPerSecond != 0.f || LiftCm != 0.f));
}

void AGreylineMovingMesh::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    Elapsed += DeltaSeconds;
    // Off-screen props have no collision. Keep time for phase continuity on re-entry.
    if (!GetStaticMeshComponent()->WasRecentlyRendered(.35f) && Elapsed>.5f) return;
    const FQuat Spin(LocalAxis.GetSafeNormal(), FMath::DegreesToRadians(Elapsed * DegreesPerSecond));
    const double Height = LiftCm * FMath::Sin(UE_TWO_PI * Elapsed / FMath::Max(.1f, PeriodSeconds));
    SetActorLocationAndRotation(RestPose.GetLocation() + FVector::UpVector * Height,
        RestPose.GetRotation() * Spin, false, nullptr, ETeleportType::TeleportPhysics);
}
