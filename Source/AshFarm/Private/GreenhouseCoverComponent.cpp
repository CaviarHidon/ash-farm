#include "GreenhouseCoverComponent.h"

#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

UGreenhouseCoverComponent::UGreenhouseCoverComponent()
{
    UpgradeTag = FGameplayTag::RequestGameplayTag(FName(TEXT("Farm.Upgrade.Greenhouse")), false);
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> CoverMesh(
        TEXT("/Game/PolygonFarm/Meshes/Buildings/SM_Bld_Greenhouse_01.SM_Bld_Greenhouse_01"));
    if (CoverMesh.Succeeded())
    {
        SetStaticMesh(CoverMesh.Object);
    }
    SetRelativeScale3D(FVector(0.85f, 1.05f, 0.65f));
}
