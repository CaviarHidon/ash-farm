#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmInteractable.h"
#include "CombatTypes.h"
#include "ExpeditionCache.generated.h"

class UStaticMeshComponent;
class UExpeditionLoadoutComponent;
class APlayerController;

UCLASS()
class ASHFARM_API AExpeditionCache : public AActor, public IFarmInteractable
{
    GENERATED_BODY()
public:
    AExpeditionCache();
    virtual void OnFarmSelected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmDeselected_Implementation(APlayerController* Controller) override;
    virtual void OnFarmInteracted_Implementation(APlayerController* Controller) override;
    void Configure(FName InCacheId,const TArray<FCombatLootEntry>& Entries,float RestockSeconds=0.f);
    UFUNCTION(BlueprintPure,Category="Loot") float RestockRemaining() const;

    UPROPERTY(VisibleAnywhere,Category="Loot") TObjectPtr<UStaticMeshComponent> Mesh;
    UPROPERTY(EditAnywhere,Category="Loot") FName CacheId;
    UPROPERTY(EditAnywhere,Category="Loot") TArray<FCombatLootEntry> Contents;
    UPROPERTY(VisibleAnywhere,Category="Loot") bool bCollected=false;

private:
    void BuildLocker();
    float RestockInterval=0.f;
    double ReadyAt=0.;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Lamp;
};
