#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EclipseWarden.generated.h"

class UPointLightComponent;
class UStaticMeshComponent;

/** Cosmetic guardian. Spawn at arena floor level with local X facing the entrance. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AEclipseWarden : public AActor
{
    GENERATED_BODY()

public:
    AEclipseWarden();

    /** World-space telegraph target. Remaining is the seal count, zero dismisses the guardian. */
    void SetPhase(int32 Remaining, bool bCharging, FVector Target);
    virtual void Tick(float DeltaSeconds) override;

private:
    virtual void BeginPlay() override;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Body;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Eye;
    UPROPERTY(Transient)
    TObjectPtr<UPointLightComponent> Glow;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Ray;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Forewings;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Hindwings;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Claws;

    FVector AimPoint = FVector::ZeroVector;
    int32 Seals = 3;
    bool bAiming = false;
    float Charge = 0.f;
    float Pulse = 0.f;
    float Vanish = 0.f;
    float Beat = 0.f;
    float Age = 0.f;
};
