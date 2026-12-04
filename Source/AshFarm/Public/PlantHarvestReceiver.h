#pragma once

#include "CoreMinimal.h"
#include "PlantTypes.h"
#include "UObject/Interface.h"
#include "PlantHarvestReceiver.generated.h"

UINTERFACE(BlueprintType)
class ASHFARM_API UPlantHarvestReceiver : public UInterface
{
    GENERATED_BODY()
};

/** True means the ENTIRE yield has been accepted exactly once.
 * False must leave the recipient unchanged. M04 implements this contract. */
class ASHFARM_API IPlantHarvestReceiver
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "作物|收获")
    bool TryReceiveHarvest(const FPlantYield& Yield);
};
