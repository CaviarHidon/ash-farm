#pragma once

#include "CoreMinimal.h"
#include "FarmBuildingTypes.h"
#include "FarmInteractable.h"
#include "GameFramework/Actor.h"
#include "FarmBuilding.generated.h"

class UBoxComponent;
class UFarmCoolingComponent;
class UFarmHighlightComponent;
class UStaticMeshComponent;

UCLASS(Blueprintable)
class ASHFARM_API AFarmBuilding : public AActor, public IFarmInteractable
{
    GENERATED_BODY()

public:
    AFarmBuilding();

    void Configure(const FFarmBuildingRecipe& Recipe);

    UFUNCTION(BlueprintPure, Category="Farm|Building")
    FGameplayTag GetBuildingType() const { return BuildingType; }

    virtual void OnFarmSelected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmDeselected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;

protected:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Farm|Building")
    TObjectPtr<UStaticMeshComponent> BuildingMesh;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Farm|Building")
    TObjectPtr<UBoxComponent> Footprint;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Farm|Building")
    TObjectPtr<UFarmHighlightComponent> Highlight;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Farm|Building")
    TObjectPtr<UFarmCoolingComponent> Cooling;

    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Farm|Building")
    FGameplayTag BuildingType;
};
