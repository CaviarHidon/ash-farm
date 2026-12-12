#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FarmGameMode.generated.h"

class UFarmStockRuleComponent;

/** Main-map rules that keep the existing top-down pawn and use farm controls. */
UCLASS()
class ASHFARM_API AFarmGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AFarmGameMode();

    UFUNCTION(BlueprintPure, Category = "Farm|Rules")
    int32 GetLowStockEventCount() const;

    UFUNCTION(BlueprintPure, Category = "Farm|Rules")
    int32 GetLowStockReminderCount() const;

private:
    UPROPERTY(VisibleDefaultsOnly, Category = "Farm|Rules")
    TObjectPtr<UFarmStockRuleComponent> StockRules;
};
