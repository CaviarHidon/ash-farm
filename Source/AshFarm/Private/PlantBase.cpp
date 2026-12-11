#include "PlantBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogAshFarmPlant, Log, All);

bool UPlantBase::ValidateConfig(const FPlantConfig& C, FString& Reason)
{
    Reason.Reset();
    if (!C.PlantClass || !C.PlantClass->IsChildOf(StaticClass())
        || C.PlantClass->HasAnyClassFlags(CLASS_Abstract | CLASS_Deprecated | CLASS_NewerVersionExists))
    {
        Reason = TEXT("InvalidPlantClass");
    }
    else if (C.SeedItemId.IsNone() || C.HarvestItemId.IsNone() || C.HarvestAmount <= 0)
    {
        Reason = TEXT("InvalidItemsOrYield");
    }
    else if (!FMath::IsFinite(C.GrowthSeconds) || C.GrowthSeconds <= 0.0f
        || !FMath::IsFinite(C.WaterUsePerGrowthSecond) || C.WaterUsePerGrowthSecond < 0.0f
        || !FMath::IsFinite(C.GrowthSeconds * C.WaterUsePerGrowthSecond)
        || !FMath::IsFinite(C.IdealMoistureRatio) || C.IdealMoistureRatio <= 0.0f || C.IdealMoistureRatio > 1.0f)
    {
        Reason = TEXT("InvalidGrowthOrWater");
    }
    else if (!FMath::IsFinite(C.MinTemperature) || !FMath::IsFinite(C.IdealTemperature)
        || !FMath::IsFinite(C.MaxTemperature) || C.MinTemperature >= C.IdealTemperature
        || C.IdealTemperature >= C.MaxTemperature
        || !FMath::IsFinite(C.RadiationTolerance) || C.RadiationTolerance <= 0.0f
        || !FMath::IsFinite(C.ToxicityTolerance) || C.ToxicityTolerance <= 0.0f)
    {
        Reason = TEXT("InvalidEnvironmentRange");
    }
    else if (C.SeedlingMesh.IsNull() || C.GrowingMesh.IsNull() || C.MatureMesh.IsNull()
        || C.MeshScale.ContainsNaN() || C.MeshOffset.ContainsNaN()
        || C.MeshScale.GetMin() <= 0.0)
    {
        Reason = TEXT("InvalidPresentation");
    }
    return Reason.IsEmpty();
}

bool UPlantBase::Initialize(FName InRow, const FPlantConfig& InConfig)
{
    FString Reason;
    if (bInitialized || InRow.IsNone() || !ValidateConfig(InConfig, Reason) || !IsA(InConfig.PlantClass))
    {
        return false;
    }
    CropRow = InRow;
    Config = InConfig;
    Progress = 0.0f;
    bInitialized = true;
    return true;
}

float UPlantBase::GetEnvironmentMultiplier(const FPlantEnvironment& E) const
{
    if (!bInitialized || !FMath::IsFinite(E.MoistureRatio) || !FMath::IsFinite(E.AvailableWater)
        || !FMath::IsFinite(E.FertilityRatio) || !FMath::IsFinite(E.SoilGrowthMultiplier)
        || !FMath::IsFinite(E.Temperature) || !FMath::IsFinite(E.Radiation) || !FMath::IsFinite(E.Toxicity)
        || E.AvailableWater <= 0.0f || E.MoistureRatio <= 0.0f || E.FertilityRatio <= 0.0f
        || E.Radiation < 0.0f || E.Toxicity < 0.0f)
    {
        return 0.0f;
    }
    const float Water = EvaluateMoisture(FMath::Clamp(E.MoistureRatio / Config.IdealMoistureRatio, 0.0f, 1.0f));
    const float Temperature = E.Temperature <= Config.IdealTemperature
        ? (E.Temperature - Config.MinTemperature) / (Config.IdealTemperature - Config.MinTemperature)
        : (Config.MaxTemperature - E.Temperature) / (Config.MaxTemperature - Config.IdealTemperature);
    const float Radiation = 1.0f - FMath::Clamp(E.Radiation / Config.RadiationTolerance, 0.0f, 1.0f);
    const float Toxicity = 1.0f - FMath::Clamp(E.Toxicity / Config.ToxicityTolerance, 0.0f, 1.0f);
    return FMath::Clamp(E.SoilGrowthMultiplier, 0.0f, 1.5f)
        * Water * FMath::Clamp(Temperature, 0.0f, 1.0f) * Radiation * Toxicity;
}

float UPlantBase::Grow(float DeltaSeconds, const FPlantEnvironment& Environment)
{
    if (!bInitialized || IsMature() || !FMath::IsFinite(DeltaSeconds) || DeltaSeconds <= 0.0f)
    {
        return 0.0f;
    }
    const float Multiplier = GetEnvironmentMultiplier(Environment);
    const bool bNowPaused = Multiplier <= 0.0f;
    if (bNowPaused != bPaused)
    {
        bPaused = bNowPaused;
        UE_LOG(LogAshFarmPlant, Log, TEXT("%s growth %s"), *CropRow.ToString(), bPaused ? TEXT("paused") : TEXT("resumed"));
    }
    if (bNowPaused)
    {
        return 0.0f;
    }

    float DeltaProgress = FMath::Min(1.0f - Progress, DeltaSeconds / Config.GrowthSeconds * Multiplier);
    if (!FMath::IsFinite(Environment.WaterUseMultiplier) || Environment.WaterUseMultiplier < 0.0f)
    {
        return 0.0f;
    }
    const float WaterPerCycle = Config.WaterUsePerGrowthSecond * Config.GrowthSeconds
        * FMath::Clamp(Environment.WaterUseMultiplier, 0.0f, 1.0f);
    if (WaterPerCycle > 0.0f)
    {
        DeltaProgress = FMath::Min(DeltaProgress, Environment.AvailableWater / WaterPerCycle);
    }
    Progress = FMath::Clamp(Progress + DeltaProgress, 0.0f, 1.0f);
    if (IsMature())
    {
        UE_LOG(LogAshFarmPlant, Log, TEXT("%s matured: %s x%d"), *CropRow.ToString(), *Config.HarvestItemId.ToString(), Config.HarvestAmount);
    }
    return FMath::Max(0.0f, DeltaProgress * WaterPerCycle);
}

FPlantYield UPlantBase::GetYield() const
{
    FPlantYield Yield;
    if (IsMature())
    {
        Yield.CropRow = CropRow;
        Yield.ItemId = Config.HarvestItemId;
        Yield.Amount = Config.HarvestAmount;
    }
    return Yield;
}

int32 UPlantBase::GetVisualStage() const
{
    return IsMature() ? 2 : (Progress >= 0.33f ? 1 : 0);
}

TSoftObjectPtr<UStaticMesh> UPlantBase::GetStageMesh() const
{
    switch (GetVisualStage())
    {
    case 2: return Config.MatureMesh;
    case 1: return Config.GrowingMesh;
    default: return Config.SeedlingMesh;
    }
}

float UPlantBase::EvaluateMoisture(float RelativeToIdeal) const { return RelativeToIdeal; }
float UCarrotPlant::EvaluateMoisture(float RelativeToIdeal) const { return FMath::Sqrt(RelativeToIdeal); }
float UCabbagePlant::EvaluateMoisture(float RelativeToIdeal) const { return FMath::Square(RelativeToIdeal); }
