#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "FarmInteractable.generated.h"

class APlayerController;

UINTERFACE(BlueprintType)
class ASHFARM_API UFarmInteractable : public UInterface
{
    GENERATED_BODY()
};

class ASHFARM_API IFarmInteractable
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Farm|Interaction")
    void OnFarmSelected(APlayerController* Controller);

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Farm|Interaction")
    void OnFarmDeselected(APlayerController* Controller);

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Farm|Interaction")
    void OnFarmInteracted(APlayerController* Controller);
};
