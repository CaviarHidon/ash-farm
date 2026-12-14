#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmInteractable.h"
#include "HandPump.generated.h"

struct FGameplayTag;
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
    float GetMaxWater() const { return MaxWater; }

    UFUNCTION(BlueprintPure, Category = "手压井|耐久")
    float GetDurability() const { return Durability; }

    UFUNCTION(BlueprintCallable, Category = "手压井|耐久")
    void SetDurability(float NewDurability);

    UFUNCTION(BlueprintSetter, Category = "手压井|耐久")
    void SetBroken(bool bBroken);

    UFUNCTION(CallInEditor, Category = "手压井|测试", meta = (DisplayName = "应用测试耐久"))
    void DebugSetDurability();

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
#if WITH_EDITOR
    virtual void PostEditChangeProperty(FPropertyChangedEvent& PropertyChangedEvent) override;
#endif

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<USceneComponent> Root;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UStaticMeshComponent> Mesh;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UFarmHighlightComponent> HighlightComponent;

    UPROPERTY(VisibleDefaultsOnly, BlueprintReadOnly, Category = "手压井|组件")
    TObjectPtr<UFarmCoolingComponent> CoolingComponent;

private:
    friend class UDurabilityComponent;
    void AssignDurability(float Current);
    void AnnounceDurability(float Previous, float Current);

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "最大井水量"))
    float MaxWater = 100.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "初始井水量"))
    float InitialWater = 0.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "手压井|供水",
        meta = (AllowPrivateAccess = "true", ClampMin = "0.0", DisplayName = "每次压水量"))
    float WaterPerPress = 30.0f;

    UPROPERTY(EditDefaultsOnly, Category = "手压井|预警", meta = (ClampMin = "0.0", DisplayName = "低水位阈值"))
    float LowWaterThreshold = 10.0f;

    UPROPERTY(EditDefaultsOnly, Category = "手压井|预警", meta = (ClampMin = "0.0", ClampMax = "100.0", DisplayName = "低耐久阈值"))
    float LowDurabilityThreshold = 20.0f;

    UPROPERTY(Transient, VisibleInstanceOnly, BlueprintReadOnly, Category = "手压井|耐久",
        meta = (AllowPrivateAccess = "true", DisplayName = "当前耐久"))
    float Durability = 100.0f;

    UPROPERTY(EditInstanceOnly, Category = "手压井|测试", meta = (ClampMin = "0.0", ClampMax = "100.0", DisplayName = "测试耐久值"))
    float DebugDurability = 100.0f;

    UPROPERTY(EditAnywhere, BlueprintSetter = SetBroken, Category = "手压井|供水",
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
    void PublishValueEvent(const FGameplayTag& Tag, float Previous, float Current);
    float ReportWaterOperation(const TCHAR* Operation, const TCHAR* Rejection, float Requested, float Actual,
        float WaterBefore, const APlantBed* TargetBed = nullptr, float MoistureBefore = 0.0f);
};
