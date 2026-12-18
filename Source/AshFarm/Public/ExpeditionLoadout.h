#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "ExpeditionLoadout.generated.h"

class ABasinAnimal;
class UStaticMeshComponent;

UCLASS(ClassGroup=(Combat), meta=(BlueprintSpawnableComponent))
class ASHFARM_API UExpeditionLoadoutComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UExpeditionLoadoutComponent();
    virtual void BeginPlay() override;

    bool Fire(FHitResult* OutHit=nullptr);
    bool TakeHit(float Damage, AActor* InstigatorActor=nullptr);
    int32 Loot(FName ResourceId, int32 Quantity);
    int32 Deposit(class UAshFarmInventorySubsystem* Inventory, FName ResourceId);
    int32 DepositAll(class UAshFarmInventorySubsystem* Inventory);
    void AttachWeapon();

    UFUNCTION(BlueprintPure, Category="Combat") int32 GetAmmo() const { return Ammo; }
    UFUNCTION(BlueprintPure, Category="Combat") float GetHealth() const { return Health; }
    UFUNCTION(BlueprintPure, Category="Combat") int32 GetCarryQuantity(FName ResourceId) const;
    UFUNCTION(BlueprintPure, Category="Combat") bool HasRifle() const { return bHasRifle; }

private:
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> WeaponMesh;
    UPROPERTY(Transient) TMap<FName,int32> Carry;
    UPROPERTY(Transient) bool bHasRifle=false;
    UPROPERTY(Transient) int32 Ammo=0;
    UPROPERTY(Transient) float Health=100.f;
    float NextShotTime=0.f;
    float InvulnerableUntil=0.f;
};
