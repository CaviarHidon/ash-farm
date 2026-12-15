#pragma once

#include "CoreMinimal.h"
#include "FarmInteractable.h"
#include "GameFramework/Actor.h"
#include "GreylineConsole.generated.h"

/** A small query-only target in front of a physical console on Main. */
UCLASS()
class ASHFARM_API AGreylineConsole : public AActor, public IFarmInteractable
{
    GENERATED_BODY()
public:
    AGreylineConsole();
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category="Homestead")
    bool bResidence = false;

    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;
    bool CanUse(const APlayerController* PC) const;
    bool LightsOn() const { return bLit; }
    void ToggleLights();
    int32 MinutesLeft() const;
    bool BeginRest();
    void EndRest();
    static TArray<class APlantBed*> AvailableBeds(UWorld* World);
private:
    void CheckClock();
    bool bLit = true;
    int32 WakeAt = 0;
    int32 PreviousRate = 1;
};
