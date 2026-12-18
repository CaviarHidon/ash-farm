#include "ExpeditionCache.h"

#include "AshFarmInventorySubsystem.h"
#include "AshFarmWarehouse.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "ExpeditionLoadout.h"
#include "FarmHighlightComponent.h"
#include "FarmPlayerController.h"
#include "GameFramework/PlayerController.h"
#include "UObject/ConstructorHelpers.h"

AExpeditionCache::AExpeditionCache()
{
    PrimaryActorTick.bCanEverTick=false;
    USceneComponent* Root=CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);
    Mesh=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("SupplyCache"));
    Mesh->SetupAttachment(Root);
    Mesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Mesh->SetCollisionObjectType(ECC_WorldDynamic);
    Mesh->SetCollisionResponseToAllChannels(ECR_Ignore);
    Mesh->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    Mesh->SetGenerateOverlapEvents(false);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Crate(TEXT("/Game/PolygonFarm/Meshes/Props/SM_Prop_Crate_01.SM_Prop_Crate_01"));
    if (Crate.Succeeded()) Mesh->SetStaticMesh(Crate.Object);
    Mesh->SetRelativeScale3D(FVector(.82f));
    auto* Highlight=CreateDefaultSubobject<UFarmHighlightComponent>(TEXT("Highlight"));
    (void)Highlight;
    Tags.Add(TEXT("CombatLoot"));
}

void AExpeditionCache::Configure(FName Id,const TArray<FCombatLootEntry>& Entries)
{
    CacheId=Id;
    Contents=Entries;
    bCollected=Contents.IsEmpty();
}

void AExpeditionCache::OnFarmSelected_Implementation(APlayerController* Controller)
{
    if (auto* H=FindComponentByClass<UFarmHighlightComponent>()) H->SetHighlighted(true);
}

void AExpeditionCache::OnFarmDeselected_Implementation(APlayerController* Controller)
{
    if (auto* H=FindComponentByClass<UFarmHighlightComponent>()) H->SetHighlighted(false);
}

void AExpeditionCache::OnFarmInteracted_Implementation(APlayerController* Controller)
{
    if (bCollected || !IsValid(Controller)) return;
    auto* PC=Cast<AFarmPlayerController>(Controller);
    auto* Loadout=PC ? PC->GetExpeditionLoadout() : nullptr;
    if (!Loadout) return;
    bool bChanged=false;
    for (int32 Index=Contents.Num()-1;Index>=0;--Index)
    {
        auto& Entry=Contents[Index];
        if (Entry.Kind==ECombatLootKind::Weapon && Loadout->HasRifle()) continue;
        const int32 Accepted=Loadout->Loot(Entry.ResourceId,Entry.Quantity);
        if (Accepted<=0) continue;
        bChanged=true;
        Entry.Quantity-=Accepted;
        if (Entry.Quantity<=0 || Entry.Kind==ECombatLootKind::Weapon) Contents.RemoveAt(Index);
    }
    if (bChanged && Contents.IsEmpty())
    {
        bCollected=true;
        SetActorHiddenInGame(true);
        SetActorEnableCollision(false);
    }
}
