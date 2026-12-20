#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "FarmStreetworks.generated.h"

/** Shared curb sections, railway fittings and street furniture for Main. */
UCLASS()
class ASHFARM_API UFarmStreetworks final : public UWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual void OnWorldBeginPlay(UWorld& InWorld) override;

    /** Compare the dressing pass in a running game without changing any gameplay geometry. */
    UFUNCTION(BlueprintCallable, Category="Farm|Streetworks")
    void SetDetailVisible(bool bVisible);

    UFUNCTION(BlueprintPure, Category="Farm|Streetworks")
    int32 PlacedCount() const { return Count; }

private:
    TWeakObjectPtr<AActor> Owner;
    int32 Count = 0;
};
