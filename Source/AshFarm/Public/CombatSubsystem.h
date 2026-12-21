#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "CombatSubsystem.generated.h"

UCLASS()
class ASHFARM_API UCombatSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    void InstallMainCaches();
    void RegisterCombatResources();
    void RegisterMonsterTrophy(int32 ClanId,FVector Location);
};
