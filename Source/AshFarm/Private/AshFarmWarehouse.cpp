#include "AshFarmWarehouse.h"

#include "AshFarmInventorySubsystem.h"
#include "FarmHighlightComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

DEFINE_LOG_CATEGORY_STATIC(LogAshFarmWarehouse, Log, All);

AAshFarmWarehouse::AAshFarmWarehouse()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

    WarehouseMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("WarehouseMesh"));
    WarehouseMesh->SetupAttachment(GetRootComponent());

    AccessZone = CreateDefaultSubobject<UBoxComponent>(TEXT("AccessZone"));
    AccessZone->SetupAttachment(GetRootComponent());
    AccessZone->InitBoxExtent(FVector(60.0f, 60.0f, 70.0f));
    AccessZone->SetRelativeLocation(FVector(0.0f, 0.0f, 70.0f));
    AccessZone->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    AccessZone->SetCollisionResponseToAllChannels(ECR_Ignore);
    AccessZone->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    AccessZone->SetGenerateOverlapEvents(false);
    HighlightComponent = CreateDefaultSubobject<UFarmHighlightComponent>(TEXT("HighlightComponent"));
}

void AAshFarmWarehouse::OnFarmSelected_Implementation(APlayerController* Controller)
{
    if (HighlightComponent) HighlightComponent->SetHighlighted(true);
    UE_LOG(LogAshFarmWarehouse, Display, TEXT("Selected warehouse %s"), *GetName());
}

void AAshFarmWarehouse::OnFarmDeselected_Implementation(APlayerController* Controller)
{
    if (HighlightComponent) HighlightComponent->SetHighlighted(false);
}

void AAshFarmWarehouse::OnFarmInteracted_Implementation(APlayerController* Controller)
{
    PrintInventory();
}

UAshFarmInventorySubsystem* AAshFarmWarehouse::GetInventory() const
{
    if (IsActorBeingDestroyed() || !GetWorld() || !GetWorld()->IsGameWorld())
    {
        return nullptr;
    }
    return UGameInstance::GetSubsystem<UAshFarmInventorySubsystem>(GetGameInstance());
}

bool AAshFarmWarehouse::TryReceiveHarvest_Implementation(const FPlantYield& Yield)
{
    UAshFarmInventorySubsystem* Inventory = GetInventory();
    return Inventory && IPlantHarvestReceiver::Execute_TryReceiveHarvest(Inventory, Yield);
}

void AAshFarmWarehouse::PrintInventory()
{
    if (const UAshFarmInventorySubsystem* Inventory = GetInventory())
    {
        UE_LOG(LogAshFarmWarehouse, Display, TEXT("Warehouse: %d / %d"), Inventory->GetUsedCapacity(), Inventory->GetCapacity());
        for (const FAshFarmInventoryEntry& Entry : Inventory->GetEntries(NAME_None, true))
        {
            UE_LOG(LogAshFarmWarehouse, Display, TEXT("  %s (%s): %d"),
                *Entry.DisplayName.ToString(), *Entry.ResourceId.ToString(), Entry.Quantity);
        }
    }
}

void AAshFarmWarehouse::ApplyDebugCapacity()
{
    if (UAshFarmInventorySubsystem* Inventory = GetInventory())
    {
        const bool bApplied = Inventory->SetCapacity(DebugCapacity);
        UE_LOG(LogAshFarmWarehouse, Display, TEXT("Warehouse capacity request %d: %s (used %d / %d)"),
            DebugCapacity, bApplied ? TEXT("applied") : TEXT("below current stock"),
            Inventory->GetUsedCapacity(), Inventory->GetCapacity());
    }
}
