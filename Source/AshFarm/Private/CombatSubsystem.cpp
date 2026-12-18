#include "CombatSubsystem.h"
#include "AshFarmInventorySubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExpeditionCache.h"
#include "ExpeditionLoadout.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

void UCombatSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    // Main game mode calls RegisterCombatResources/InstallMainCaches after inventory init.

}

void UCombatSubsystem::RegisterCombatResources()
{
    if (UGameInstance* Instance=GetWorld()?GetWorld()->GetGameInstance():nullptr)
    {
        auto* Inventory=Instance->GetSubsystem<UAshFarmInventorySubsystem>();
        if (!Inventory) return;
        for (const auto& Pair:TArray<FAshFarmResourceDefinition>{
            {TEXT("Ammo_556"),TEXT("Combat"),FText::FromString(TEXT("5.56 弹药"))},
            {TEXT("Scrap"),TEXT("Material"),FText::FromString(TEXT("废料"))},
            {TEXT("Maw_Trophy"),TEXT("Combat"),FText::FromString(TEXT("地魁战利品"))},
            {TEXT("Weapon_Rifle"),TEXT("Combat"),FText::FromString(TEXT("CC0 卡宾枪"))}})
            Inventory->RegisterResource(Pair);
    }
}

void UCombatSubsystem::InstallMainCaches()
{
    UWorld* World=GetWorld();
    if (!World || UGameplayStatics::GetCurrentLevelName(World,true)!=TEXT("Main")) return;
    if (TActorIterator<AExpeditionCache> It(World); It) return;
    auto Spawn=[World](FName Id,FVector Location,const TArray<FCombatLootEntry>& Entries)
    {
        auto* Cache=World->SpawnActor<AExpeditionCache>(Location,FRotator::ZeroRotator);
        if (!Cache) return;
        Cache->Configure(Id,Entries);
        Cache->SetActorLabel(TEXT("CombatCache_")+Id.ToString());
        Cache->SetFolderPath(TEXT("Expedition/Cache"));
    };
    const auto Loot=[](FName Id,FName Category,int32 Quantity,ECombatLootKind Kind,const TCHAR* Label)
    {
        FCombatLootEntry Entry; Entry.ResourceId=Id; Entry.Category=Category;
        Entry.Quantity=Quantity; Entry.Kind=Kind; Entry.DisplayName=FText::FromString(Label); return Entry;
    };
    // A side alcove beside the surveyed west cargo lane, clear of the capsule path.
    FVector West(-301,-4080,-8);
    // The converted southern causeway carries the player toward the 04 BASIN gate.
    FVector Basin(-18000,5100,0);
    Spawn(TEXT("CityWestSupply"),West,{
        Loot(TEXT("Weapon_Rifle"),TEXT("Combat"),1,ECombatLootKind::Weapon,TEXT("CC0 卡宾枪")),
        Loot(TEXT("Ammo_556"),TEXT("Combat"),30,ECombatLootKind::Ammunition,TEXT("5.56 弹药")),
        Loot(TEXT("Water"),TEXT("Water"),5,ECombatLootKind::Supply,TEXT("净水")),
        Loot(TEXT("Wood"),TEXT("Material"),4,ECombatLootKind::Supply,TEXT("木材")),
        Loot(TEXT("Seed_Carrot"),TEXT("Seed"),2,ECombatLootKind::Supply,TEXT("胡萝卜种子"))});
    Spawn(TEXT("BasinApproachSupply"),Basin,{
        Loot(TEXT("Ammo_556"),TEXT("Combat"),15,ECombatLootKind::Ammunition,TEXT("5.56 弹药")),
        Loot(TEXT("Scrap"),TEXT("Material"),5,ECombatLootKind::Supply,TEXT("废料")),
        Loot(TEXT("Water"),TEXT("Water"),3,ECombatLootKind::Supply,TEXT("净水"))});
}

void UCombatSubsystem::RegisterMonsterTrophy(int32 ClanId,FVector Location)
{
    if (!GetWorld()) return;
    auto* Cache=GetWorld()->SpawnActor<AExpeditionCache>(Location+FVector(0,0,24),FRotator::ZeroRotator);
    if (!Cache) return;
    FCombatLootEntry Trophy;
    Trophy.ResourceId=TEXT("Maw_Trophy");
    Trophy.Category=TEXT("Combat");
    Trophy.Quantity=1;
    Trophy.Kind=ECombatLootKind::Trophy;
    Trophy.DisplayName=FText::FromString(TEXT("地魁战利品"));
    Cache->Configure(FName(*FString::Printf(TEXT("MawTrophy_%d"),ClanId)),{Trophy});
    Cache->SetActorLabel(FString::Printf(TEXT("Maw_Trophy_%d"),ClanId));
    Cache->SetFolderPath(TEXT("Expedition/Trophies"));
}
