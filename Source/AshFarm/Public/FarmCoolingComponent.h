#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FarmCoolingComponent.generated.h"

/** Independent equipment cooldown, reusable on a pump or building. */
UCLASS(ClassGroup=(AshFarm), meta=(BlueprintSpawnableComponent))
class ASHFARM_API UFarmCoolingComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UFarmCoolingComponent();

    UFUNCTION(BlueprintCallable, Category="Farm|Cooling")
    bool TryActivate();

    UFUNCTION(BlueprintPure, Category="Farm|Cooling")
    float GetRemainingSeconds() const;

    UFUNCTION(BlueprintPure, Category="Farm|Cooling")
    bool IsReady() const { return GetRemainingSeconds() <= 0.0f; }

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Farm|Cooling", meta=(ClampMin="0.0"))
    float CooldownSeconds = 0.5f;

private:
    double ReadyAt = 0.0;
};
