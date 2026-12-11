#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "GameplayTagContainer.h"
#include "GreenhouseCoverComponent.generated.h"

/** Optional greenhouse shell that reduces crop water consumption. */
UCLASS(ClassGroup=(AshFarm), meta=(BlueprintSpawnableComponent))
class ASHFARM_API UGreenhouseCoverComponent : public UStaticMeshComponent
{
    GENERATED_BODY()

public:
    UGreenhouseCoverComponent();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Farm|Greenhouse")
    FGameplayTag UpgradeTag;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Farm|Greenhouse", meta=(ClampMin="0.0", ClampMax="1.0"))
    float WaterUseMultiplier = 0.5f;
};
