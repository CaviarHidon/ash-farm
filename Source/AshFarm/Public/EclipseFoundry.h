#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EclipseFoundry.generated.h"

class UPointLightComponent;
class UStaticMeshComponent;

/** Furnace crab. Origin at floor level, local +X points toward the player. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AEclipseFoundry : public AActor
{
    GENERATED_BODY()

public:
    AEclipseFoundry();

    /** The basin owns attack timing and damage. A release strikes, zero health collapses. */
    void SetPhase(int32 Remaining, bool bCharging, FVector Target);
    virtual void Tick(float DeltaSeconds) override;

private:
    virtual void BeginPlay() override;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Body;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Heart;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Plume;
    UPROPERTY(Transient)
    TObjectPtr<UPointLightComponent> Hearth;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Pincers;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Jaws;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Legs;

    FVector AimPoint = FVector::ZeroVector;
    int32 Plates = 3;
    bool bWindingUp = false;
    float Clock = 0.f;
    float Windup = 0.f;
    float Impact = 0.f;
    float Recoil = 0.f;
    float Collapse = 0.f;
    float Facing = 0.f;
};
