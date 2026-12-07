#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Engine/DataTable.h"
#include "Engine/StaticMesh.h"
#include "Engine/GameInstance.h"
#include "Components/StaticMeshComponent.h"
#include "AshFarmInventorySubsystem.h"
#include "HandPump.h"
#include "M03HarvestReceiver.h"
#include "PlantBase.h"
#include "PlantBed.h"
#include "UObject/UnrealType.h"
#include <limits>

namespace M03Tests
{
    constexpr auto Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;

    UDataTable* Table()
    {
        return LoadObject<UDataTable>(nullptr, TEXT("/Game/0_/Data/DT_Plants.DT_Plants"));
    }

    FPlantConfig Config(TSubclassOf<UPlantBase> Class = UCarrotPlant::StaticClass())
    {
        FPlantConfig C;
        C.PlantClass = Class;
        C.SeedItemId = TEXT("Seed_Carrot");
        C.HarvestItemId = TEXT("Crop_Carrot");
        C.GrowthSeconds = 10.0f;
        C.SeedlingMesh = TSoftObjectPtr<UStaticMesh>(FSoftObjectPath(TEXT("/Game/PolygonFarm/Meshes/Plants/SM_Prop_Carrot_01_S.SM_Prop_Carrot_01_S")));
        C.GrowingMesh = TSoftObjectPtr<UStaticMesh>(FSoftObjectPath(TEXT("/Game/PolygonFarm/Meshes/Plants/SM_Prop_Carrot_01_M.SM_Prop_Carrot_01_M")));
        C.MatureMesh = TSoftObjectPtr<UStaticMesh>(FSoftObjectPath(TEXT("/Game/PolygonFarm/Meshes/Plants/SM_Prop_Carrot_01_L.SM_Prop_Carrot_01_L")));
        return C;
    }
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM03ConfigTest, "AshFarm.M03.Configuration", M03Tests::Flags)
bool FM03ConfigTest::RunTest(const FString& Parameters)
{
    UDataTable* Table = M03Tests::Table();
    if (!TestNotNull(TEXT("Committed DataTable loads"), Table)) return false;
    TestTrue(TEXT("Correct row structure"), Table->GetRowStruct() == FPlantConfig::StaticStruct());
    for (FName Row : {FName(TEXT("Carrot")), FName(TEXT("Cabbage"))})
    {
        const FPlantConfig* C = Table->FindRow<FPlantConfig>(Row, TEXT("M03 test"));
        if (!TestNotNull(*Row.ToString(), C)) continue;
        FString Reason;
        TestTrue(TEXT("Valid cultivar configuration"), UPlantBase::ValidateConfig(*C, Reason));
        TestNotNull(TEXT("Seedling mesh resolves"), C->SeedlingMesh.LoadSynchronous());
        TestNotNull(TEXT("Growing mesh resolves"), C->GrowingMesh.LoadSynchronous());
        TestNotNull(TEXT("Mature mesh resolves"), C->MatureMesh.LoadSynchronous());
    }
    FString Reason;
    auto C = M03Tests::Config();
    C.GrowthSeconds = 0;
    TestFalse(TEXT("Reject zero duration"), UPlantBase::ValidateConfig(C, Reason));
    C = M03Tests::Config(); C.GrowthSeconds = std::numeric_limits<float>::quiet_NaN();
    TestFalse(TEXT("Reject NaN duration"), UPlantBase::ValidateConfig(C, Reason));
    C = M03Tests::Config(); C.MaxTemperature = C.IdealTemperature;
    TestFalse(TEXT("Reject inverted temperature range"), UPlantBase::ValidateConfig(C, Reason));
    C = M03Tests::Config(); C.HarvestAmount = -1;
    TestFalse(TEXT("Reject negative yield"), UPlantBase::ValidateConfig(C, Reason));
    C = M03Tests::Config(); C.PlantClass = UPlantBase::StaticClass();
    TestFalse(TEXT("Reject abstract plant class"), UPlantBase::ValidateConfig(C, Reason));
    C = M03Tests::Config(); C.MatureMesh.Reset();
    TestFalse(TEXT("Reject missing presentation"), UPlantBase::ValidateConfig(C, Reason));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM03GrowthTest, "AshFarm.M03.EnvironmentAndLifecycle", M03Tests::Flags)
bool FM03GrowthTest::RunTest(const FString& Parameters)
{
    auto* Carrot = NewObject<UCarrotPlant>();
    auto* Cabbage = NewObject<UCabbagePlant>();
    TestTrue(TEXT("Initialize root crop"), Carrot->Initialize(TEXT("Carrot"), M03Tests::Config()));
    TestTrue(TEXT("Initialize leafy crop"), Cabbage->Initialize(TEXT("Cabbage"), M03Tests::Config(UCabbagePlant::StaticClass())));
    TestFalse(TEXT("Cannot reset a running plant"), Carrot->Initialize(TEXT("Carrot"), M03Tests::Config()));
    FPlantEnvironment E;
    TestEqual(TEXT("Ideal environment multiplier"), Carrot->GetEnvironmentMultiplier(E), 1.0f);
    Carrot->Grow(2, E);
    TestEqual(TEXT("Progress follows elapsed time"), Carrot->GetProgress(), 0.2f);
    TestEqual(TEXT("Seedling visual selected"), Carrot->GetVisualStage(), 0);
    E.MoistureRatio = 0; E.AvailableWater = 0;
    Carrot->Grow(100, E);
    TestEqual(TEXT("Dry crop pauses"), Carrot->GetProgress(), 0.2f);
    E = FPlantEnvironment();
    Carrot->Grow(2, E);
    TestEqual(TEXT("Water restores growth"), Carrot->GetProgress(), 0.4f);
    TestEqual(TEXT("Growing visual selected"), Carrot->GetVisualStage(), 1);
    E.MoistureRatio = 0.125f;
    TestTrue(TEXT("Virtual moisture response differs by crop type"), Carrot->GetEnvironmentMultiplier(E) > Cabbage->GetEnvironmentMultiplier(E));
    E = FPlantEnvironment(); E.SoilGrowthMultiplier = 0.5f;
    TestEqual(TEXT("M01 poor soil multiplier retained"), Carrot->GetEnvironmentMultiplier(E), 0.5f);
    E.SoilGrowthMultiplier = 1.5f;
    TestEqual(TEXT("M01 fertile soil multiplier retained"), Carrot->GetEnvironmentMultiplier(E), 1.5f);
    E.FertilityRatio = 0;
    TestEqual(TEXT("Exhausted fertility pauses growth"), Carrot->GetEnvironmentMultiplier(E), 0.0f);
    E = FPlantEnvironment(); E.Temperature = 10;
    TestEqual(TEXT("Temperature affects growth"), Carrot->GetEnvironmentMultiplier(E), 0.5f);
    E.Temperature = -10;
    TestEqual(TEXT("Outside temperature range pauses growth"), Carrot->GetEnvironmentMultiplier(E), 0.0f);
    E = FPlantEnvironment(); E.Radiation = 50;
    TestEqual(TEXT("Radiation reduces growth"), Carrot->GetEnvironmentMultiplier(E), 0.5f);
    E.Radiation = 100;
    TestEqual(TEXT("Radiation limit pauses growth"), Carrot->GetEnvironmentMultiplier(E), 0.0f);
    E = FPlantEnvironment(); E.Toxicity = 100;
    TestEqual(TEXT("Toxicity limit pauses growth"), Carrot->GetEnvironmentMultiplier(E), 0.0f);
    E = FPlantEnvironment(); E.Temperature = std::numeric_limits<float>::quiet_NaN();
    Carrot->Grow(100, E);
    TestEqual(TEXT("Invalid environment preserves progress"), Carrot->GetProgress(), 0.4f);
    E = FPlantEnvironment();
    Carrot->Grow(-1, E);
    Carrot->Grow(std::numeric_limits<float>::infinity(), E);
    TestEqual(TEXT("Invalid time preserves progress"), Carrot->GetProgress(), 0.4f);
    E.AvailableWater = 0.1f;
    const float Used = Cabbage->Grow(1000, E);
    TestTrue(TEXT("Cannot consume more water than bed owns"), Used <= 0.10001f);
    TestTrue(TEXT("Water availability limits progress"), Cabbage->GetProgress() < 1.0f);
    E = FPlantEnvironment();
    Carrot->Grow(1000, E);
    TestTrue(TEXT("Crop reaches maturity"), Carrot->IsMature());
    TestEqual(TEXT("Progress clamped to one"), Carrot->GetProgress(), 1.0f);
    TestEqual(TEXT("Mature plant consumes no further water"), Carrot->Grow(1000, E), 0.0f);
    TestEqual(TEXT("Mature yield has configured quantity"), Carrot->GetYield().Amount, 3);
    TestEqual(TEXT("Mature visual selected"), Carrot->GetVisualStage(), 2);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM03BedTest, "AshFarm.M03.BedHarvestAndReplant", M03Tests::Flags)
bool FM03BedTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    UWorld* World = Fixture.GetTestWorld();
    auto* Inventory = World->GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
    if (!TestNotNull(TEXT("Game instance warehouse supplies seeds"), Inventory)) return false;
    Inventory->AddResource(TEXT("Seed_Carrot"), 1);
    Inventory->AddResource(TEXT("Seed_Cabbage"), 2);
    auto* Bed = World->SpawnActor<APlantBed>();
    auto* OtherBed = World->SpawnActor<APlantBed>();
    auto* Pump = World->SpawnActor<AHandPump>();
    auto* Receiver = World->SpawnActor<AM03HarvestReceiver>();
    Bed->PlantConfigTable = OtherBed->PlantConfigTable = M03Tests::Table();
    Bed->FertilityLossPerSecond = OtherBed->FertilityLossPerSecond = 0;
    if (!Fixture.BeginPlayInTestWorld()) return false;
    TestTrue(TEXT("Plant carrot"), Bed->PlantSeed(TEXT("Carrot")));
    TestTrue(TEXT("Independent bed plants cabbage"), OtherBed->PlantSeed(TEXT("Cabbage")));
    if (!Bed->CurrentPlant || !OtherBed->CurrentPlant) return false;
    UPlantBase* Original = Bed->CurrentPlant;
    TestFalse(TEXT("Occupied bed rejects replacement"), Bed->PlantSeed(TEXT("Cabbage")));
    TestTrue(TEXT("Rejected planting preserves plant"), Bed->CurrentPlant == Original);
    TestFalse(TEXT("Unripe harvest rejected"), Bed->Harvest(Receiver));
    Bed->AdvancePlantGrowth(2);
    const float Progress = Bed->CurrentPlant->GetProgress();
    TestTrue(TEXT("Bed advances crop"), Progress > 0);
    TestEqual(TEXT("Other bed unchanged"), OtherBed->CurrentPlant->GetProgress(), 0.0f);
    Bed->Moisture = 0;
    Bed->AdvancePlantGrowth(10);
    TestEqual(TEXT("Dry bed pauses crop"), Bed->CurrentPlant->GetProgress(), Progress);
    Pump->PressPump(); Pump->PressPump();
    TestEqual(TEXT("M02 water transfer remains exact"), Pump->WaterBed(Bed, 25), 25.0f);
    Bed->AdvancePlantGrowth(2);
    TestTrue(TEXT("M02 watering resumes M03 growth"), Bed->CurrentPlant->GetProgress() > Progress);
    Bed->Moisture = 100;
    Bed->AdvancePlantGrowth(10000);
    TestTrue(TEXT("Mature on bed"), Bed->CurrentPlant->IsMature());
    CollectGarbage(RF_NoFlags);
    TestTrue(TEXT("Bed owns plant across garbage collection"), IsValid(Bed->CurrentPlant));
    TestFalse(TEXT("Missing receiver retains crop"), Bed->Harvest(nullptr));
    TestFalse(TEXT("Wrong receiver retains crop"), Bed->Harvest(Pump));
    Receiver->bAcceptHarvest = false;
    TestFalse(TEXT("Rejected delivery retains crop"), Bed->Harvest(Receiver));
    TestEqual(TEXT("No receipt on rejection"), Receiver->AcceptedBatches, 0);
    TestTrue(TEXT("Mature crop retained after rejection"), Bed->CurrentPlant == Original && Original->IsMature());
    Receiver->bAcceptHarvest = true;
    TestTrue(TEXT("Accepted harvest succeeds"), Bed->Harvest(Receiver));
    TestNull(TEXT("Successful delivery clears bed"), Bed->CurrentPlant.Get());
    TestEqual(TEXT("Exactly one receipt"), Receiver->AcceptedBatches, 1);
    TestEqual(TEXT("Configured product delivered"), Receiver->LastAcceptedYield.ItemId, FName(TEXT("Crop_Carrot")));
    TestFalse(TEXT("Repeated harvest cannot duplicate yield"), Bed->Harvest(Receiver));
    TestEqual(TEXT("Still exactly one receipt"), Receiver->AcceptedBatches, 1);
    TestFalse(TEXT("Unknown row leaves bed empty"), Bed->PlantSeed(TEXT("DoesNotExist")));
    TestNull(TEXT("Invalid row did not allocate current crop"), Bed->CurrentPlant.Get());
    TestTrue(TEXT("Same bed replants different cultivar"), Bed->PlantSeed(TEXT("Cabbage")));
    TestTrue(TEXT("Configured concrete type instantiated"), Bed->CurrentPlant->IsA<UCabbagePlant>());
    TestEqual(TEXT("New lifecycle starts at zero"), Bed->CurrentPlant->GetProgress(), 0.0f);
    Fixture.ForwardErrorMessages(this);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM03WaterTest, "AshFarm.M03.M02WaterRegression", M03Tests::Flags)
bool FM03WaterTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    auto* Bed = Fixture.GetTestWorld()->SpawnActor<APlantBed>();
    auto* Pump = Fixture.GetTestWorld()->SpawnActor<AHandPump>();
    if (!Fixture.BeginPlayInTestWorld()) return false;
    Bed->Moisture = 50;
    TestEqual(TEXT("Press 1"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Press 2"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Take 25"), Pump->TakeWater(25), 25.0f);
    TestEqual(TEXT("Water 25"), Pump->WaterBed(Bed, 25), 25.0f);
    FBoolProperty* Broken = FindFProperty<FBoolProperty>(AHandPump::StaticClass(), TEXT("bIsBroken"));
    if (!TestNotNull(TEXT("Existing M02 broken flag"), Broken)) return false;
    Broken->SetPropertyValue_InContainer(Pump, true);
    TestEqual(TEXT("Broken press"), Pump->PressPump(), 0.0f);
    TestEqual(TEXT("Broken take"), Pump->TakeWater(25), 0.0f);
    TestEqual(TEXT("Broken water"), Pump->WaterBed(Bed, 25), 0.0f);
    Broken->SetPropertyValue_InContainer(Pump, false);
    TestEqual(TEXT("Limited by available water"), Pump->WaterBed(Bed, 25), 10.0f);
    TestEqual(TEXT("Empty take"), Pump->TakeWater(25), 0.0f);
    TestEqual(TEXT("Empty water"), Pump->WaterBed(Bed, 25), 0.0f);
    TestEqual(TEXT("Refill"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Limited by bed capacity"), Pump->WaterBed(Bed, 25), 15.0f);
    TestEqual(TEXT("Saturated bed"), Pump->WaterBed(Bed, 25), 0.0f);
    TestEqual(TEXT("Fill 45"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Fill 75"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Partial to full"), Pump->PressPump(), 25.0f);
    TestEqual(TEXT("Already full"), Pump->PressPump(), 0.0f);
    TestEqual(TEXT("Final well water"), Pump->GetCurrentWater(), 100.0f);
    TestEqual(TEXT("Final bed moisture"), Bed->GetMoisture(), 100.0f);
    TestEqual(TEXT("Negative water rejected"), Pump->WaterBed(Bed, -1), 0.0f);
    Bed->Destroy();
    TestEqual(TEXT("Destroyed bed rejected"), Pump->WaterBed(Bed, 25), 0.0f);
    Fixture.ForwardErrorMessages(this);
    return true;
}

#endif
