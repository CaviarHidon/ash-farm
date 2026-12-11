#include "FarmCoolingComponent.h"

#include "Engine/World.h"

UFarmCoolingComponent::UFarmCoolingComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

float UFarmCoolingComponent::GetRemainingSeconds() const
{
    const UWorld* World = GetWorld();
    if (!World || !World->IsGameWorld())
    {
        return 0.0f;
    }
    return static_cast<float>(FMath::Max(0.0, ReadyAt - World->GetTimeSeconds()));
}

bool UFarmCoolingComponent::TryActivate()
{
    UWorld* World = GetWorld();
    if (!World || !World->IsGameWorld() || !FMath::IsFinite(CooldownSeconds) || CooldownSeconds < 0.0f || !IsReady())
    {
        return false;
    }
    ReadyAt = World->GetTimeSeconds() + CooldownSeconds;
    return true;
}
