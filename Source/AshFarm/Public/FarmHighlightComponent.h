#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FarmHighlightComponent.generated.h"

/** Optional selection feedback shared by buildings and equipment. */
UCLASS(ClassGroup=(AshFarm), meta=(BlueprintSpawnableComponent))
class ASHFARM_API UFarmHighlightComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UFarmHighlightComponent();

    UFUNCTION(BlueprintCallable, Category="Farm|Selection")
    void SetHighlighted(bool bHighlighted);

    UFUNCTION(BlueprintPure, Category="Farm|Selection")
    bool IsHighlighted() const { return bSelected; }

private:
    bool bSelected = false;
};
