#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "AshFarmInventorySubsystem.h"
#include "AshFarmWarehouse.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DataTable.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "PlantBase.h"
#include "PlantBed.h"
#include "PlantHarvestReceiver.h"
#include "Tests/AutomationCommon.h"

namespace M04Tests
{
    constexpr auto Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;

    AAshFarmWarehouse* SpawnStation(UWorld* World, FAutomationTestBase& Test)
    {
        UClass* Class = LoadClass<AAshFarmWarehouse>(nullptr,
            TEXT("/Game/0_/Warehouse/Greyline/BP_Warehouse.BP_Warehouse_C"));
        if (!Test.TestNotNull(TEXT("Greyline station Blueprint is available"), Class)) return nullptr;
        AAshFarmWarehouse* Station = World->SpawnActor<AAshFarmWarehouse>(Class, FVector::ZeroVector, FRotator::ZeroRotator);
        Test.TestNotNull(TEXT("Greyline station spawns"), Station);
        return Station;
    }

    bool CheckShelf(FAutomationTestBase& Test, const AAshFarmWarehouse& Station, FName Resource, int32 ExpectedGroups)
    {
        for (int32 Level = 1; Level <= 3; ++Level)
        {
            const FName Tag(*FString::Printf(TEXT("Stock_%s_%d"), *Resource.ToString(), Level));
            const TArray<UActorComponent*> Matches = Station.GetComponentsByTag(UStaticMeshComponent::StaticClass(), Tag);
            if (!Test.TestEqual(*FString::Printf(TEXT("One shelf mesh for %s"), *Tag.ToString()), Matches.Num(), 1)) return false;
            const UStaticMeshComponent* Display = CastChecked<UStaticMeshComponent>(Matches[0]);
            Test.TestTrue(TEXT("Shelf mesh asset loaded"), Display->GetStaticMesh() != nullptr);
            Test.TestEqual(*Tag.ToString(), Display->IsVisible(), Level <= ExpectedGroups);
        }
        return true;
    }

    UAshFarmInventorySubsystem* StartEmptyWarehouse(FTestWorldWrapper& Fixture, FAutomationTestBase& Test)
    {
        if (!Fixture.CreateTestWorld(EWorldType::Game))
        {
            Fixture.ForwardErrorMessages(&Test);
            return nullptr;
        }
        UGameInstance* Game = Fixture.GetTestWorld()->GetGameInstance();
        UAshFarmInventorySubsystem* Inventory = Game ? Game->GetSubsystem<UAshFarmInventorySubsystem>() : nullptr;
        if (Test.TestNotNull(TEXT("The running game instance owns the warehouse"), Inventory))
        {
            for (const FAshFarmInventoryEntry& Entry : Inventory->GetEntries())
            {
                Inventory->RemoveResource(Entry.ResourceId, Entry.Quantity);
            }
        }
        return Inventory;
    }
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM04CapacityTest, "AshFarm.M04.InventoryCapacityAndQueries", M04Tests::Flags)
bool FM04CapacityTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    UAshFarmInventorySubsystem* Inventory = M04Tests::StartEmptyWarehouse(Fixture, *this);
    if (!Inventory) return false;

    const FName Wood(TEXT("Wood"));
    const FName Water(TEXT("Water"));
    TestTrue(TEXT("Wood registered at game startup"), Inventory->HasResource(Wood));
    TestTrue(TEXT("Water registered at game startup"), Inventory->HasResource(Water));
    TestTrue(TEXT("Start with a 100-unit warehouse"), Inventory->SetCapacity(100));
    TestEqual(TEXT("Accept 50 wood"), Inventory->AddResource(Wood, 50), 50);
    TestEqual(TEXT("Of the next 80 wood only 50 fit"), Inventory->AddResource(Wood, 80), 50);
    TestEqual(TEXT("Take 30 wood"), Inventory->RemoveResource(Wood, 30), 30);
    TestEqual(TEXT("Documented example ends with 70 wood"), Inventory->GetQuantity(Wood), 70);
    TestEqual(TEXT("Water can take only the 30 remaining slots"), Inventory->AddResource(Water, 50), 30);
    TestEqual(TEXT("No free capacity"), Inventory->GetFreeCapacity(), 0);
    TestFalse(TEXT("Cannot shrink below total stock"), Inventory->SetCapacity(99));

    const TArray<FAshFarmInventoryEntry> Matches = Inventory->FindResources(
        [](const FAshFarmInventoryEntry& Entry) { return Entry.Quantity > 50; });
    if (TestEqual(TEXT("Only one resource is above 50"), Matches.Num(), 1))
    {
        TestEqual(TEXT("Predicate returned wood"), Matches[0].ResourceId, Wood);
        TestEqual(TEXT("Query returns current stock"), Matches[0].Quantity, 70);
    }
    TestEqual(TEXT("Over-removal takes only the available wood"), Inventory->RemoveResource(Wood, 100), 70);
    TestEqual(TEXT("Wood quantity stops at zero"), Inventory->GetQuantity(Wood), 0);
    TestEqual(TEXT("Unknown ID cannot consume space"), Inventory->AddResource(TEXT("MissingTestResource"), 1), 0);
    TestEqual(TEXT("Negative withdrawal cannot create stock"), Inventory->RemoveResource(Water, -5), 0);
    TestEqual(TEXT("Inventory still contains just the 30 water"), Inventory->GetUsedCapacity(), 30);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM04FarmCycleTest, "AshFarm.M04.PlantConsumeAndWarehouseHarvest", M04Tests::Flags)
bool FM04FarmCycleTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    UAshFarmInventorySubsystem* Inventory = M04Tests::StartEmptyWarehouse(Fixture, *this);
    if (!Inventory) return false;
    UWorld* World = Fixture.GetTestWorld();
    APlantBed* Bed = World->SpawnActor<APlantBed>();
    AAshFarmWarehouse* Warehouse = M04Tests::SpawnStation(World, *this);
    AAshFarmWarehouse* SecondWarehouse = World->SpawnActor<AAshFarmWarehouse>();
    if (!TestNotNull(TEXT("Plant bed spawns"), Bed) || !TestNotNull(TEXT("Warehouse spawns"), Warehouse)
        || !TestNotNull(TEXT("Second warehouse spawns"), SecondWarehouse)) return false;

    const FName Row(TEXT("Carrot"));
    Bed->PlantConfigTable = LoadObject<UDataTable>(nullptr, TEXT("/Game/0_/Data/DT_Plants.DT_Plants"));
    if (!TestNotNull(TEXT("M03 plant data table is available"), Bed->PlantConfigTable.Get())) return false;
    const FPlantConfig* Config = Bed->PlantConfigTable->FindRow<FPlantConfig>(Row, TEXT("M04 test"));
    if (!TestNotNull(TEXT("M03 carrot row exists"), Config)) return false;
    if (!Fixture.BeginPlayInTestWorld())
    {
        Fixture.ForwardErrorMessages(this);
        return false;
    }
    TestTrue(TEXT("Both warehouse actors use the game instance's inventory"),
        Warehouse->GetInventory() == Inventory && SecondWarehouse->GetInventory() == Inventory);
    TestTrue(TEXT("M03 seed ID registered at startup"), Inventory->HasResource(Config->SeedItemId));
    TestTrue(TEXT("M03 product ID registered at startup"), Inventory->HasResource(Config->HarvestItemId));
    TestFalse(TEXT("Cannot plant without a seed"), Bed->PlantSeed(Row));
    TestNull(TEXT("Failed planting leaves the bed empty"), Bed->CurrentPlant.Get());

    TestEqual(TEXT("Restock two matching seeds"), Inventory->AddResource(Config->SeedItemId, 2), 2);
    UDataTable* TeamTable = Bed->PlantConfigTable.Get();
    UDataTable* InvalidTable = NewObject<UDataTable>();
    InvalidTable->RowStruct = FPlantConfig::StaticStruct();
    FPlantConfig InvalidProduct = *Config;
    InvalidProduct.HarvestItemId = TEXT("Wood");
    InvalidTable->AddRow(Row, InvalidProduct);
    Bed->PlantConfigTable = InvalidTable;
    TestFalse(TEXT("An invalid product category cannot leave a crop stranded at harvest"), Bed->PlantSeed(Row));
    TestEqual(TEXT("A bad product keeps both seeds"), Inventory->GetQuantity(Config->SeedItemId), 2);
    Bed->PlantConfigTable = TeamTable;
    TestFalse(TEXT("Invalid cultivar rejected"), Bed->PlantSeed(TEXT("MissingTestCultivar")));
    TestEqual(TEXT("Rejected planting keeps both seeds"), Inventory->GetQuantity(Config->SeedItemId), 2);
    if (!TestTrue(TEXT("Plant with a stocked seed"), Bed->PlantSeed(Row))) return false;
    TestEqual(TEXT("Successful planting consumes exactly one seed"), Inventory->GetQuantity(Config->SeedItemId), 1);
    TestFalse(TEXT("Planting an occupied bed fails"), Bed->PlantSeed(Row));
    TestEqual(TEXT("Occupied bed does not consume another seed"), Inventory->GetQuantity(Config->SeedItemId), 1);
    TestFalse(TEXT("An unripe crop cannot be collected"), Bed->HarvestToWarehouse());
    Bed->Moisture = 100.0f;
    Bed->AdvancePlantGrowth(10000.0f);
    UPlantBase* MatureCrop = Bed->CurrentPlant.Get();
    if (!TestTrue(TEXT("The M03 crop matured"), MatureCrop && MatureCrop->IsMature())) return false;

    // The seed that remains takes one slot, leaving exactly one slot short of a full harvest.
    TestTrue(TEXT("Set capacity to one whole yield"), Inventory->SetCapacity(Config->HarvestAmount));
    const FString BeforeRejection = Warehouse->GetTerminalReadout().ToString();
    TestTrue(TEXT("Terminal reports one occupied slot out of three"), BeforeRejection.Contains(TEXT("1 / 3")));
    M04Tests::CheckShelf(*this, *Warehouse, Config->HarvestItemId, 0);
    TestFalse(TEXT("Warehouse actor refuses a batch that does not fit"), Bed->Harvest(Warehouse));
    TestTrue(TEXT("Refusal preserves the same mature crop"), Bed->CurrentPlant.Get() == MatureCrop);
    TestEqual(TEXT("No partial batch was credited"), Inventory->GetQuantity(Config->HarvestItemId), 0);
    TestEqual(TEXT("Refusal preserves space and other stock"), Inventory->GetUsedCapacity(), 1);
    TestEqual(TEXT("Refused harvest leaves the terminal unchanged"), Warehouse->GetTerminalReadout().ToString(), BeforeRejection);
    M04Tests::CheckShelf(*this, *Warehouse, Config->HarvestItemId, 0);

    Inventory->RemoveResource(Config->SeedItemId, 1);
    TestTrue(TEXT("Retry accepts the entire harvest"), Bed->HarvestToWarehouse());
    TestNull(TEXT("Accepted batch clears the bed"), Bed->CurrentPlant.Get());
    TestEqual(TEXT("The whole configured yield reached storage"), Inventory->GetQuantity(Config->HarvestItemId), Config->HarvestAmount);
    TestTrue(TEXT("Terminal reports the newly filled warehouse"), Warehouse->GetTerminalReadout().ToString().Contains(TEXT("3 / 3")));
    M04Tests::CheckShelf(*this, *Warehouse, Config->HarvestItemId, 1);
    TestFalse(TEXT("A second warehouse cannot re-collect the same bed"), Bed->Harvest(SecondWarehouse));
    TestEqual(TEXT("Repeated collection leaves stock unchanged"), Inventory->GetQuantity(Config->HarvestItemId), Config->HarvestAmount);
    Warehouse->Destroy();
    if (!TestTrue(TEXT("Another warehouse still accesses the farm inventory"), SecondWarehouse->GetInventory() == Inventory)) return false;
    TestEqual(TEXT("Removing the first warehouse preserves stock"), Inventory->GetQuantity(Config->HarvestItemId), Config->HarvestAmount);
    Inventory->RemoveResource(Config->HarvestItemId, Config->HarvestAmount);
    Inventory->AddResource(Config->SeedItemId, 1);
    if (!TestTrue(TEXT("The bed accepts another planting"), Bed->PlantSeed(Row))) return false;
    Bed->Moisture = 100.0f;
    Bed->AdvancePlantGrowth(10000.0f);
    TestTrue(TEXT("The other warehouse accepts the next full harvest"), Bed->Harvest(SecondWarehouse));
    TestEqual(TEXT("Physical delivery credits the same inventory"), Inventory->GetQuantity(Config->HarvestItemId), Config->HarvestAmount);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM04StockDisplayTest, "AshFarm.M04.GreylineStockDisplay", M04Tests::Flags)
bool FM04StockDisplayTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    UAshFarmInventorySubsystem* Inventory = M04Tests::StartEmptyWarehouse(Fixture, *this);
    if (!Inventory) return false;
    UWorld* World = Fixture.GetTestWorld();
    // BeginPlay must read stock that existed before any display actor subscribed.
    const FName Water(TEXT("Water"));
    Inventory->AddResource(Water, 10);
    AAshFarmWarehouse* Station = M04Tests::SpawnStation(World, *this);
    if (!Station) return false;
    if (!Fixture.BeginPlayInTestWorld())
    {
        Fixture.ForwardErrorMessages(this);
        return false;
    }
    M04Tests::CheckShelf(*this, *Station, Water, 3);
    TestTrue(TEXT("The terminal reads existing stock on arrival"), Station->GetTerminalReadout().ToString().Contains(TEXT("10 / 100")));
    Inventory->RemoveResource(Water, 10);

    for (const FName Resource : {Water, FName(TEXT("Wood")), FName(TEXT("Seed_Carrot")), FName(TEXT("Seed_Cabbage")),
                                 FName(TEXT("Crop_Carrot")), FName(TEXT("Crop_Cabbage"))})
    {
        const TArray<FAshFarmInventoryEntry> Entries = Inventory->GetEntries(NAME_None, true);
        const FAshFarmInventoryEntry* Entry = Entries.FindByPredicate(
            [Resource](const FAshFarmInventoryEntry& Item) { return Item.ResourceId == Resource; });
        if (!TestNotNull(TEXT("Displayed resource has a catalog entry"), Entry)) return false;
        const FString Label = Entry->DisplayName.IsEmpty() ? Resource.ToString() : Entry->DisplayName.ToString();
        for (const int32 Quantity : {0, 1, 3, 4, 9, 10, 9, 3, 0})
        {
            const int32 Delta = Quantity - Inventory->GetQuantity(Resource);
            if (Delta > 0) Inventory->AddResource(Resource, Delta);
            if (Delta < 0) Inventory->RemoveResource(Resource, -Delta);
            const int32 Groups = (Quantity >= 1) + (Quantity >= 4) + (Quantity >= 10);
            M04Tests::CheckShelf(*this, *Station, Resource, Groups);
            TArray<FString> Lines;
            Station->GetTerminalReadout().ToString().ParseIntoArrayLines(Lines);
            TestTrue(TEXT("Terminal row shows the resource and its exact quantity"),
                Lines.Contains(FString::Printf(TEXT("%s   %d"), *Label, Quantity)));
            TestEqual(TEXT("Displaying goods does not credit inventory"), Inventory->GetUsedCapacity(), Quantity);
        }
    }
    Inventory->SetCapacity(42);
    TestTrue(TEXT("Terminal receives capacity-only changes"), Station->GetTerminalReadout().ToString().Contains(TEXT("0 / 42")));
    const UBoxComponent* Query = Cast<UBoxComponent>(Station->GetDefaultSubobjectByName(TEXT("AccessZone")));
    if (!TestNotNull(TEXT("The registration query volume exists"), Query)) return false;
    const FVector Center = Query->GetComponentLocation();
    // Face the register from its public side at eye level, in the same axes as the real FBX.
    FHitResult Hit;
    const FVector Eye = Center + FVector(0, 95, 61);
    TestTrue(TEXT("Aiming at the terminal hits its query volume first"),
        World->LineTraceSingleByChannel(Hit, Eye, Center + FVector(0, -100, 53), ECC_Visibility) && Hit.GetComponent() == Query);
    return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
