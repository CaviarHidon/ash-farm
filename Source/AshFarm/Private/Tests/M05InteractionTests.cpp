#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "AshFarmWarehouse.h"
#include "GameFramework/Character.h"
#include "Components/StaticMeshComponent.h"
#include "FarmInteractable.h"
#include "FarmPlayerController.h"
#include "HandPump.h"
#include "PlantBed.h"
#include "Tests/AutomationCommon.h"

namespace M05Tests
{
    constexpr auto Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM05SelectionTest, "AshFarm.M05.SelectSwitchAndDestroy", M05Tests::Flags)
bool FM05SelectionTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game))
    {
        Fixture.ForwardErrorMessages(this);
        return false;
    }
    UWorld* World = Fixture.GetTestWorld();
    AFarmPlayerController* Controller = World->SpawnActor<AFarmPlayerController>();
    APlantBed* Bed = World->SpawnActor<APlantBed>();
    AHandPump* Pump = World->SpawnActor<AHandPump>();
    AAshFarmWarehouse* Warehouse = World->SpawnActor<AAshFarmWarehouse>();
    if (!TestNotNull(TEXT("Controller created"), Controller)
        || !TestNotNull(TEXT("Bed created"), Bed)
        || !TestNotNull(TEXT("Pump created"), Pump)
        || !TestNotNull(TEXT("Warehouse created"), Warehouse)) return false;
    if (!Fixture.BeginPlayInTestWorld())
    {
        Fixture.ForwardErrorMessages(this);
        return false;
    }

    TestTrue(TEXT("Bed implements farm interface"), Bed->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()));
    TestTrue(TEXT("Pump implements farm interface"), Pump->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()));
    TestTrue(TEXT("Warehouse implements farm interface"), Warehouse->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()));
    TestTrue(TEXT("Select bed"), Controller->SelectFarmActor(Bed));
    TestTrue(TEXT("Bed remains selected"), Controller->GetSelectedFarmActor() == Bed);
    TestTrue(TEXT("Switch to pump"), Controller->SelectFarmActor(Pump));
    TestTrue(TEXT("Pump selected"), Controller->GetSelectedFarmActor() == Pump);
    const float Before = Pump->GetCurrentWater();
    TestTrue(TEXT("Pump interaction dispatched"), Controller->InteractWithSelected());
    TestTrue(TEXT("Pumping increased water"), Pump->GetCurrentWater() > Before);
    TestTrue(TEXT("Switch to warehouse"), Controller->SelectFarmActor(Warehouse));
    TestTrue(TEXT("Warehouse interaction dispatched"), Controller->InteractWithSelected());
    TestFalse(TEXT("Noninteractable actor clears selection"), Controller->SelectFarmActor(World->SpawnActor<AActor>()));
    TestNull(TEXT("Selection cleared"), Controller->GetSelectedFarmActor());
    TestTrue(TEXT("Reselect bed"), Controller->SelectFarmActor(Bed));
    Bed->Destroy();
    TestNull(TEXT("Destroyed bed not retained"), Controller->GetSelectedFarmActor());
    TestFalse(TEXT("Cannot interact with destroyed bed"), Controller->InteractWithSelected());
    TestFalse(TEXT("Cannot set destination without a pawn"), Controller->SetFarmDestination(FVector(500.0f, 0.0f, 0.0f)));
    ACharacter* Character = World->SpawnActor<ACharacter>();
    if (TestNotNull(TEXT("Character created"), Character))
    {
        Controller->Possess(Character);
        TestTrue(TEXT("Can set a floor destination"), Controller->SetFarmDestination(FVector(500.0f, 0.0f, 0.0f)));
        Controller->Tick(0.016f);
        TestTrue(TEXT("Destination drives character movement input"), Character->GetPendingMovementInputVector().SizeSquared() > 0.0f);
        TestFalse(TEXT("Reject nonfinite destination"), Controller->SetFarmDestination(FVector(NAN, 0.0f, 0.0f)));
    }
    return true;
}

#endif
