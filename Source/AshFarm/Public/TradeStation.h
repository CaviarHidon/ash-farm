#pragma once

#include "CoreMinimal.h"
#include "FarmInteractable.h"
#include "GameFramework/Actor.h"
#include "TradeStation.generated.h"

/** Point of access to the world's market. No stock or currency is owned by the radio. */
UCLASS(Blueprintable)
class ASHFARM_API ATradeStation : public AActor, public IFarmInteractable
{
    GENERATED_BODY()

public:
    ATradeStation();
    static ATradeStation* Find(UWorld* World);
    static void InstallAtWarehouse(UWorld* World);

    UFUNCTION(BlueprintCallable, Category="Trade")
    bool RequestTrade(FName ResourceId, int32 Quantity, bool bBuying);

    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;
};
