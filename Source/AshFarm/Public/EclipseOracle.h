#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EclipseOracle.generated.h"

class UPointLightComponent;
class UStaticMeshComponent;
class UMaterialInterface;

/** Observatory guardian. Its actor origin is the centre of the arena floor. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AEclipseOracle : public AActor
{
    GENERATED_BODY()

public:
    AEclipseOracle();

    /** Target uses world space. Zero remaining seals immediately disables weapon queries. */
    void SetPhase(int32 Remaining, bool bCharging, FVector Target);
    virtual void Tick(float DeltaSeconds) override;

private:
    virtual void BeginPlay() override;

    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Bell;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Lens;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Lower;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Meridian;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Equator;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Beam;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Filaments;
    UPROPERTY(Transient)
    TObjectPtr<UPointLightComponent> Beacon;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> Calm;
    UPROPERTY(Transient)
    TObjectPtr<UMaterialInterface> Flare;

    FVector Aim = FVector::ZeroVector;
    int32 Seals = 3;
    bool bFocusing = false;
    float Age = 0.f;
    float Spin = 0.f;
    float Charge = 0.f;
    float Recoil = 0.f;
    float Dissolve = 0.f;
};
