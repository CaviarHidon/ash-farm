#include "FarmBuilding.h"

#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "FarmCoolingComponent.h"
#include "FarmDisaster.h"
#include "FarmHighlightComponent.h"

AFarmBuilding::AFarmBuilding()
{
    PrimaryActorTick.bCanEverTick = false;
    Footprint = CreateDefaultSubobject<UBoxComponent>(TEXT("Footprint"));
    SetRootComponent(Footprint);
    Footprint->InitBoxExtent(FVector(170.0f, 170.0f, 80.0f));
    Footprint->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
    Footprint->SetCollisionResponseToAllChannels(ECR_Ignore);
    Footprint->SetCollisionResponseToChannel(ECC_WorldDynamic, ECR_Block);
    Footprint->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    BuildingMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BuildingMesh"));
    BuildingMesh->SetupAttachment(Footprint);
    BuildingMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Highlight = CreateDefaultSubobject<UFarmHighlightComponent>(TEXT("Highlight"));
    Cooling = CreateDefaultSubobject<UFarmCoolingComponent>(TEXT("Cooling"));
    CreateDefaultSubobject<UDurabilityComponent>(TEXT("Condition"));
    CreateDefaultSubobject<UFarmProtectionComponent>(TEXT("Protection"));
}

void AFarmBuilding::Configure(const FFarmBuildingRecipe& Recipe)
{
    BuildingType = Recipe.TypeTag;
    Footprint->SetBoxExtent(Recipe.CollisionExtent);
    BuildingMesh->SetStaticMesh(Recipe.Mesh.LoadSynchronous());
    BuildingMesh->SetRelativeScale3D(FVector(0.35f));
    BuildingMesh->SetRelativeLocation(FVector(0.0f, 0.0f, -Recipe.CollisionExtent.Z));
}

void AFarmBuilding::OnFarmSelected_Implementation(APlayerController* Controller)
{
    Highlight->SetHighlighted(true);
    UE_LOG(LogTemp, Display, TEXT("Selected building %s (%s)"), *GetName(), *BuildingType.ToString());
}

void AFarmBuilding::OnFarmDeselected_Implementation(APlayerController* Controller)
{
    Highlight->SetHighlighted(false);
}

void AFarmBuilding::OnFarmInteracted_Implementation(APlayerController* Controller)
{
    if (FindComponentByClass<UDurabilityComponent>()->GetDurability() > 0.f && Cooling->TryActivate())
    {
        UE_LOG(LogTemp, Display, TEXT("Building %s is ready (%s)"), *GetName(), *BuildingType.ToString());
    }
}
