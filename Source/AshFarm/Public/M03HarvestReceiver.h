#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PlantHarvestReceiver.h"
#include "M03HarvestReceiver.generated.h"

/** M03 test receipt sink only: no inventory, capacity, spending, or persistence. */
UCLASS(BlueprintType)
class ASHFARM_API AM03HarvestReceiver : public AActor, public IPlantHarvestReceiver
{
    GENERATED_BODY()
public:
    AM03HarvestReceiver();
    virtual bool TryReceiveHarvest_Implementation(const FPlantYield& Yield) override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "M03测试", meta = (DisplayName = "接受整批收获"))
    bool bAcceptHarvest = true;
    UPROPERTY(Transient, VisibleInstanceOnly, BlueprintReadOnly, Category = "M03测试", meta = (DisplayName = "已接受批次数"))
    int32 AcceptedBatches = 0;
    UPROPERTY(Transient, VisibleInstanceOnly, BlueprintReadOnly, Category = "M03测试", meta = (DisplayName = "最后接收的收获"))
    FPlantYield LastAcceptedYield;
};
