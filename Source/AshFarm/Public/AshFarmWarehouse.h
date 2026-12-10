#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PlantHarvestReceiver.h"
#include "FarmInteractable.h"
#include "AshFarmWarehouse.generated.h"

class UAshFarmInventorySubsystem;
class UFarmHighlightComponent;
class UBoxComponent;
class UStaticMeshComponent;

/** A placeable access point to this farm's shared inventory. */
UCLASS(Blueprintable, ClassGroup = "AshFarm")
class ASHFARM_API AAshFarmWarehouse : public AActor, public IPlantHarvestReceiver, public IFarmInteractable
{
    GENERATED_BODY()

public:
    AAshFarmWarehouse();

    virtual void OnFarmSelected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmDeselected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;

    UFUNCTION(BlueprintPure, Category = "仓库", meta = (DisplayName = "获取农场库存"))
    UAshFarmInventorySubsystem* GetInventory() const;

    virtual bool TryReceiveHarvest_Implementation(const FPlantYield& Yield) override;

    UFUNCTION(CallInEditor, Category = "仓库|调试", meta = (DisplayName = "输出库存清单"))
    void PrintInventory();

    UPROPERTY(EditInstanceOnly, Category = "仓库|调试", meta = (ClampMin = "0", DisplayName = "测试总容量"))
    int32 DebugCapacity = 100;

    UFUNCTION(CallInEditor, Category = "仓库|调试", meta = (DisplayName = "应用测试总容量"))
    void ApplyDebugCapacity();

protected:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "仓库|组件", meta = (DisplayName = "仓库模型"))
    TObjectPtr<UStaticMeshComponent> WarehouseMesh;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "仓库|组件", meta = (DisplayName = "入口查询区"))
    TObjectPtr<UBoxComponent> AccessZone;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "仓库|组件")
    TObjectPtr<UFarmHighlightComponent> HighlightComponent;
};
