#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Tests/FarmEventTestListener.h"
#include "Tests/AutomationCommon.h"
#include "Engine/World.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM07Routing, "AshFarm.M07.ExactTagRouting", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FM07Routing::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    auto* Bus = Fixture.GetTestWorld()->GetSubsystem<UFarmEventSubsystem>();
    if (!TestNotNull(TEXT("World owns the event bus"), Bus)) return false;
    auto* Crop = Bus->GetChannel(FarmEvents::CropMatured());
    auto* Pump = Bus->GetChannel(FarmEvents::PumpWaterChanged());
    if (!TestNotNull(TEXT("Registered crop channel"), Crop) || !TestNotNull(TEXT("Registered pump channel"), Pump)) return false;
    TestNull(TEXT("Empty tag rejected"), Bus->GetChannel(FGameplayTag()));
    TestNull(TEXT("Building type is not an event"), Bus->GetChannel(FGameplayTag::RequestGameplayTag(TEXT("Farm.Building.Shelter"))));
    auto* CropListener = NewObject<UFarmEventTestListener>(Bus);
    auto* PumpListener = NewObject<UFarmEventTestListener>(Bus);
    Crop->OnEvent.AddUniqueDynamic(CropListener, &UFarmEventTestListener::Record);
    Pump->OnEvent.AddUniqueDynamic(PumpListener, &UFarmEventTestListener::Record);
    FFarmEvent Event;
    Event.Tag = FarmEvents::CropMatured();
    Event.BedId = 2;
    Event.ItemId = TEXT("Carrot");
    Bus->Publish(Event);
    TestEqual(TEXT("First delivery"), CropListener->Received.Num(), 1);
    Crop->OnEvent.AddUniqueDynamic(CropListener, &UFarmEventTestListener::Record);
    Bus->Publish(Event);
    TestEqual(TEXT("Duplicate bind still delivers once"), CropListener->Received.Num(), 2);
    Crop->OnEvent.RemoveDynamic(CropListener, &UFarmEventTestListener::Record);
    Bus->Publish(Event);
    TestEqual(TEXT("Removed handler stays at two"), CropListener->Received.Num(), 2);
    TestEqual(TEXT("Unrelated pump channel silent throughout"), PumpListener->Received.Num(), 0);
    return true;
}
#endif
