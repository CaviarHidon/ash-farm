#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmInteractable.h"
#include "HandPump.generated.h"

class APlantBed;
class UFarmCoolingComponent;
class UFarmHighlightComponent;
class USceneComponent;
class UStaticMeshComponent;

UCLASS(Blueprintable, ClassGroup = "AshFarm|供水系统")
class ASHFARM_API AHandPump : public AActor, public IFarmInteractable
{
    GENERATED_BODY()

public:
    AHandPump();

    virtual void OnFarmSelected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmDeselected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;

    UFUNCTION(BlueprintPure, Category = "手压井|供水", meta = (DisplayName = "获取当前井水量"))
    float GetCurrentWater() const;

    UFUNCTION(BlueprintCallable, Category = "手压井|供水", meta = (DisplayName = "压水"))
    float PressPump();

    UFUNCTION(BlueprintCallable, Category = "手压井|供水", meta = (DisplayName = "取水"))
    float TakeWater(float RequestedAmount);

    UFUNCTION(BlueprintCallable, Category = "手压井|供水", meta = (DisplayName = "给种植床浇水"))
    float WaterBed(APlantBed* TargetBed, float RequestedAmount);

    UFUNCTION(CallInEditor, Category = "手压井|测试", meta = (DisplayName = "测试压水"))
    void DebugPressPump();

    UFUNCTION(CallInEditor, Category = "手压井|测试", meta = (DisplayName = "测试取水"))
    void DebugTakeWater();

    UFUNCTION(CallInEditor, Category = "手压井|测试", meta = (DisplayName = "测试浇水"))
    void DebugWaterBed();

protected:
    virtual void BeginPlay() override;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<USceneComponent> Root;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UStaticMeshComponent> Mesh;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UFarmHighlightComponent> HighlightComponent;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UFarmCoolingComponent> CoolingComponent;

private:
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "最大井水量"))
    float MaxWater = 100.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "初始井水量"))
    float InitialWater = 0.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "每次压水量"))
    float WaterPerPress = 30.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", DisplayName = "设备损坏"))
    bool bIsBroken = false;

    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", DisplayName = "当前井水量"))
    float CurrentWater = 0.0f;

    UPROPERTY(EditInstanceOnly, Category = "手压井|测试", meta = (DisplayName = "测试目标床"))
    TObjectPtr<APlantBed> DebugTargetBed;

    UPROPERTY(EditInstanceOnly, Category = "手压井|测试", meta = (DisplayName = "测试请求量"))
    float DebugAmount = 25.0f;

    bool CanRunEditorTest() const;
    float ReportWaterOperation(const TCHAR* Operation, const TCHAR* Rejection, float Requested, float Actual,
        float WaterBefore, const APlantBed* TargetBed = nullptr, float MoistureBefore = 0.0f) const;
};
