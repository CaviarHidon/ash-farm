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
    void Configure(FName InCacheId,const TArray<FCombatLootEntry>& Entries);

    UPROPERTY(VisibleAnywhere,Category="Loot") TObjectPtr<UStaticMeshComponent> Mesh;
    UPROPERTY(EditAnywhere,Category="Loot") FName CacheId;
    UPROPERTY(EditAnywhere,Category="Loot") TArray<FCombatLootEntry> Contents;
    UPROPERTY(VisibleAnywhere,Category="Loot") bool bCollected=false;
};
