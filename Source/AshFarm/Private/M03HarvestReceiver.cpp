#include "M03HarvestReceiver.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"

AM03HarvestReceiver::AM03HarvestReceiver()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

bool AM03HarvestReceiver::TryReceiveHarvest_Implementation(const FPlantYield& Yield)
{
    if (!GetWorld() || !GetWorld()->IsGameWorld() || !bAcceptHarvest || Yield.CropRow.IsNone()
        || Yield.ItemId.IsNone() || Yield.Amount <= 0 || AcceptedBatches == MAX_int32)
    {
        return false;
    }
    LastAcceptedYield = Yield;
    ++AcceptedBatches;
    UE_LOG(LogTemp, Log, TEXT("M03 receipt #%d: %s x%d (crop %s)"), AcceptedBatches,
        *Yield.ItemId.ToString(), Yield.Amount, *Yield.CropRow.ToString());
    return true;
}
