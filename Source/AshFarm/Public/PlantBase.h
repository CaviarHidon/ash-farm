#pragma once

#include "CoreMinimal.h"
#include "PlantTypes.h"
#include "UObject/Object.h"
#include "PlantBase.generated.h"

UCLASS(Abstract, BlueprintType, Blueprintable, EditInlineNew, DefaultToInstanced)
class ASHFARM_API UPlantBase : public UObject
{
    GENERATED_BODY()

public:
    static bool ValidateConfig(const FPlantConfig& Config, FString& Reason);
    bool Initialize(FName InRow, const FPlantConfig& InConfig);

    /** Advances at most to maturity, returning the actual water consumed. */
    virtual float Grow(float DeltaSeconds, const FPlantEnvironment& Environment);

    UFUNCTION(BlueprintPure, Category = "作物")
    float GetProgress() const { return Progress; }
    UFUNCTION(BlueprintPure, Category = "作物")
    bool IsMature() const { return bInitialized && Progress >= 1.0f; }
    UFUNCTION(BlueprintPure, Category = "作物")
    FPlantYield GetYield() const;
    UFUNCTION(BlueprintPure, Category = "作物")
    float GetEnvironmentMultiplier(const FPlantEnvironment& Environment) const;

    const FPlantConfig& GetConfig() const { return Config; }
    int32 GetVisualStage() const;
    TSoftObjectPtr<UStaticMesh> GetStageMesh() const;

protected:
    virtual float EvaluateMoisture(float RelativeToIdeal) const;

private:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "作物", meta = (AllowPrivateAccess = "true"))
    FName CropRow;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "作物", meta = (AllowPrivateAccess = "true"))
    FPlantConfig Config;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "作物", meta = (AllowPrivateAccess = "true"))
    float Progress = 0.0f;
    bool bInitialized = false;
    bool bPaused = false;
};

/** Root vegetables tolerate a moderately dry bed better than leafy crops. */
UCLASS(BlueprintType, Blueprintable)
class ASHFARM_API UCarrotPlant : public UPlantBase
{
    GENERATED_BODY()
protected:
    virtual float EvaluateMoisture(float RelativeToIdeal) const override;
};

UCLASS(BlueprintType, Blueprintable)
class ASHFARM_API UCabbagePlant : public UPlantBase
{
    GENERATED_BODY()
protected:
    virtual float EvaluateMoisture(float RelativeToIdeal) const override;
};
