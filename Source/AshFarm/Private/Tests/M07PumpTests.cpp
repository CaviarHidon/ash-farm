#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Engine/World.h"
#include "FarmEventSubsystem.h"
#include "FarmEventTestListener.h"
#include "HandPump.h"
#include "PlantBed.h"
#if WITH_EDITOR
#include "UObject/UnrealType.h"
#endif

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM07PumpStateTransitions, "AshFarm.M07.PumpStateTransitions",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FM07PumpStateTransitions::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    UWorld* World = Fixture.GetTestWorld();
    AHandPump* Pump = World->SpawnActor<AHandPump>();
    APlantBed* Bed = World->SpawnActor<APlantBed>();
    if (!Fixture.BeginPlayInTestWorld()) return false;

    UFarmEventSubsystem* Bus = World->GetSubsystem<UFarmEventSubsystem>();
    if (!TestNotNull(TEXT("World bus exists"), Bus)) return false;
    auto Listen = [&](FGameplayTag Tag)
    {
        UFarmEventChannel* Channel = Bus->GetChannel(Tag);
        UFarmEventTestListener* Listener = NewObject<UFarmEventTestListener>();
        if (TestNotNull(*Tag.ToString(), Channel))
        {
            Channel->OnEvent.AddUniqueDynamic(Listener, &UFarmEventTestListener::Record);
        }
        return Listener;
    };
    UFarmEventTestListener* Water = Listen(FarmEvents::PumpWaterChanged());
    UFarmEventTestListener* LowWater = Listen(FarmEvents::PumpWaterLow());
    UFarmEventTestListener* Durability = Listen(FarmEvents::PumpDurabilityChanged());
    UFarmEventTestListener* LowDurability = Listen(FarmEvents::PumpDurabilityLow());
    UFarmEventTestListener* Broken = Listen(FarmEvents::PumpBroken());

    TestEqual(TEXT("Full press yields 30"), Pump->PressPump(), 30.0f);
    TestEqual(TEXT("Withdraw 25"), Pump->TakeWater(25), 25.0f);
    TestEqual(TEXT("Only five available for next withdrawal"), Pump->TakeWater(25), 5.0f);
    TestEqual(TEXT("Empty well rejects next withdrawal"), Pump->TakeWater(25), 0.0f);
    TestEqual(TEXT("Only three real water changes"), Water->Received.Num(), 3);
    if (!TestEqual(TEXT("30 -> 5 -> 0 crosses low water once"), LowWater->Received.Num(), 1)) return false;
    TestTrue(TEXT("Low-water source identifies pump"), LowWater->Received[0].Source == Pump);
    TestEqual(TEXT("Water before crossing"), LowWater->Received[0].PreviousValue, 30.0);
    TestEqual(TEXT("Water after crossing"), LowWater->Received[0].Value, 5.0);

    Pump->PressPump();
    Bed->Moisture = 95.0f;
    TestEqual(TEXT("Transfer limited to actual free bed moisture"), Pump->WaterBed(Bed, 30), 5.0f);
    TestEqual(TEXT("Saturated bed refuses water"), Pump->WaterBed(Bed, 30), 0.0f);
    if (!TestEqual(TEXT("Refill and partial irrigation add two events"), Water->Received.Num(), 5)) return false;
    TestEqual(TEXT("Irrigation notification uses actual amount"), Water->Received.Last().Value, 25.0);
    Bed->Moisture = 50.0f;
    TestEqual(TEXT("Irrigation reaches threshold exactly"), Pump->WaterBed(Bed, 15), 15.0f);
    TestEqual(TEXT("Second distinct low-water crossing"), LowWater->Received.Num(), 2);

    TestEqual(TEXT("Initial durability"), Pump->GetDurability(), 100.0f);
    Pump->SetDurability(20.0f);
    Pump->SetDurability(10.0f);
    Pump->SetBroken(false);
    TestEqual(TEXT("Unchecking a working pump preserves partial wear"), Pump->GetDurability(), 10.0f);
    Pump->SetDurability(0.0f);
    Pump->SetDurability(0.0f);
    TestEqual(TEXT("100 -> 20 -> 10 -> 0 -> 0 changes three times"), Durability->Received.Num(), 3);
    TestEqual(TEXT("Low durability once"), LowDurability->Received.Num(), 1);
    TestEqual(TEXT("Breakage once"), Broken->Received.Num(), 1);
    TestEqual(TEXT("Damaged pump cannot produce water"), Pump->PressPump(), 0.0f);
    TestEqual(TEXT("Broken press preserves remaining water"), Pump->GetCurrentWater(), 10.0f);
    TestEqual(TEXT("Refused press adds no notification"), Water->Received.Num(), 6);

    Pump->SetBroken(false);
    TestEqual(TEXT("Repair legacy switch restores durability"), Pump->GetDurability(), 100.0f);
    Pump->SetDurability(15.0f);
    TestEqual(TEXT("Repaired pump can re-enter low durability"), LowDurability->Received.Num(), 2);

#if WITH_EDITOR
    FBoolProperty* Property = FindFProperty<FBoolProperty>(AHandPump::StaticClass(), TEXT("bIsBroken"));
    if (!TestNotNull(TEXT("Serialized Details switch still exists"), Property)) return false;
    // Reproduce the Details panel's post-change path after the property value is written.
    Property->SetPropertyValue_InContainer(Pump, true);
    FPropertyChangedEvent Change(Property, EPropertyChangeType::ValueSet);
    static_cast<UObject*>(Pump)->PostEditChangeProperty(Change);
    TestEqual(TEXT("Details switch updates runtime durability"), Pump->GetDurability(), 0.0f);
    TestEqual(TEXT("Details breakage sends exactly one event"), Broken->Received.Num(), 2);
#endif
    Fixture.ForwardErrorMessages(this);
    return true;
}

#endif
