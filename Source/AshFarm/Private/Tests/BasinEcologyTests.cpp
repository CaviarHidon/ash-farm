#if WITH_DEV_AUTOMATION_TESTS

#include "BasinEcology.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinActivityWindows, "AshFarm.Fauna.ActivityWindows",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinActivityWindows::RunTest(const FString& Parameters)
{
    struct FWindow { int32 Minute; bool bRam; bool bNight; };
    const FWindow Times[] = {
        {0, false, true}, {299, false, true}, {300, true, true},
        {479, true, true}, {480, true, false}, {629, true, false}, {630, false, false},
        {959, false, false}, {960, true, false}, {1079, true, false}, {1080, true, true},
        {1169, true, true}, {1170, false, true}, {1439, false, true}
    };
    for (const auto& Time : Times)
    {
        for (FName Species : {FName("Ram"), FName("Fox"), FName("Jerboa")})
            TestEqual(FString::Printf(TEXT("%s active at minute %d"), *Species.ToString(), Time.Minute),
                Basin::FBehaviour::Awake(Species, Time.Minute), Species == "Ram" ? Time.bRam : Time.bNight);
    }
    Basin::FSenses Seen;
    Basin::FBehaviour Ram;
    Ram.Species = "Ram";
    Seen.Minute = 630;
    TestTrue(TEXT("Midday interrupts grazing"), Ram.Decide(Seen, 1.f, false, true) < 0.f);
    Ram.Decide(Seen, 1.f, true, false);
    TestEqual(TEXT("Rest after return"), Ram.Action, FName("Rest"));
    Seen.Minute = 960;
    TestTrue(TEXT("Leaves again at dusk"), Ram.Decide(Seen, 1.f, true, false) > 0.f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinSeedCache, "AshFarm.Fauna.SeedCache",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinSeedCache::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Mouse;
    Mouse.Species = "Jerboa";
    Mouse.Decide(Seen, 1.f, false, true);
    TestFalse(TEXT("No seed before feeding finishes"), Mouse.bCarrying);
    Mouse.Decide(Seen, .6f, false, true);
    TestTrue(TEXT("Carries the seed"), Mouse.bCarrying);
    TestEqual(TEXT("One seed removed from patch"), Mouse.Forage, 3);
    TestTrue(TEXT("Leaves the patch"), Mouse.Decide(Seen, .1f, false, true) < 0.f);
    TestEqual(TEXT("Heading to cache"), Mouse.Action, FName("Cache"));
    Seen.Hazard = "Sandstorm";
    Mouse.Decide(Seen, .1f, false, false);
    Seen.Hazard = NAME_None;
    TestTrue(TEXT("Still carrying after a brief storm"), Mouse.Decide(Seen,.1f,false,false)<0.f);
    TestEqual(TEXT("No new harvest before reaching home"), Mouse.Forage, 3);
    Seen.Minute = 480;
    Mouse.Decide(Seen, 1.f, false, false);
    TestEqual(TEXT("Daybreak cannot bank a seed en route"), Mouse.Cached, 0);
    Mouse.Decide(Seen, .1f, true, false);
    TestFalse(TEXT("Pouch empty at home"), Mouse.bCarrying);
    TestEqual(TEXT("First delivery"), Mouse.Cached, 1);
    Mouse.Decide(Seen, 10.f, true, false);
    TestEqual(TEXT("No duplicate deliveries while resting"), Mouse.Cached, 1);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinAlarm, "AshFarm.Fauna.AlarmCooldown",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinAlarm::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Mouse;
    Mouse.Species = "Jerboa";
    Mouse.Decide(Seen, 1.f, false, true);
    Seen.bDisturbed = true;
    TestTrue(TEXT("Disturbance overrides feeding"), Mouse.Decide(Seen, 1.f, false, true) < 0.f);
    TestEqual(TEXT("Flight"), Mouse.Action, FName("Flee"));
    TestEqual(TEXT("Partial feeding lost"), Mouse.Hold, 0.f);
    TestEqual(TEXT("No charge on interrupted feeding"), Mouse.Forage, 4);
    Mouse.Decide(Seen, 5.f, true, false);
    Seen.bDisturbed = false;
    TestEqual(TEXT("Last disturbance renews alarm"), Mouse.Decide(Seen, 3.75f, true, false), 0.f);
    TestEqual(TEXT("Waits under cover"), Mouse.Action, FName("Watch"));
    TestTrue(TEXT("Resumes after four quiet seconds"), Mouse.Decide(Seen, .25f, true, false) > 0.f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinHazardPriority, "AshFarm.Fauna.HazardPriority",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinHazardPriority::RunTest(const FString& Parameters)
{
    struct FEvent { FName Type; FName AtHome; };
    const FEvent Events[] = {{"AcidRain", "Cover"}, {"Sandstorm", "Hunker"}, {"Radiation", "Shelter"}};
    for (const auto& Event : Events)
    {
        Basin::FSenses Seen;
        Basin::FBehaviour Fox;
        Fox.Species = "Fox";
        Seen.bPreyOutside = true;
        Seen.bDisturbed = true;
        Seen.Hazard = Event.Type;
        TestTrue(TEXT("Retreat overrides pursuit"), Fox.Decide(Seen, .1f, false, true) < 0.f);
        TestEqual(TEXT("Disaster outranks local alarm"), Fox.Action, FName("Retreat"));
        TestEqual(TEXT("Stays at refuge"), Fox.Decide(Seen, .1f, true, false), 0.f);
        TestEqual(Event.Type.ToString(), Fox.Action, Event.AtHome);
        Seen.bDisturbed = false;
        Seen.Hazard = NAME_None;
        TestEqual(TEXT("Alarm survives the all-clear"), Fox.Decide(Seen, 1.f, true, false), 0.f);
        TestTrue(TEXT("Can leave again"), Fox.Decide(Seen, 3.f, true, false) > 0.f);
    }
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinPatchRenewal, "AshFarm.Fauna.PatchRenewal",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinPatchRenewal::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Ram;
    Ram.Species = "Ram";
    for (int32 Trip = 0; Trip < 4; ++Trip)
    {
        if (Trip==2)
        {
            TestEqual(TEXT("Some food remains for dusk"),Ram.Decide(Seen,5.f,true,false),0.f);
            TestEqual(TEXT("Two portions reserved"),Ram.Forage,2);
            Seen.Minute=960;
        }
        TestTrue(TEXT("Visits remaining forage"), Ram.Decide(Seen, 4.f, true, false) > 0.f);
        Ram.Decide(Seen, 9.f, false, true);
        TestTrue(TEXT("Leaves after grazing"), Ram.Decide(Seen, .1f, false, true) < 0.f);
        Ram.Decide(Seen, .1f, true, false);
    }
    TestEqual(TEXT("Patch exhausted"), Ram.Forage, 0);
    TestEqual(TEXT("Grazing never creates a cache"), Ram.Cached, 0);
    TestEqual(TEXT("Elapsed seconds do not regrow forage"), Ram.Decide(Seen, 90.f, true, false), 0.f);
    Seen.Day = 2;
    TestTrue(TEXT("Calendar advances, visits resume"), Ram.Decide(Seen, .1f, true, false) > 0.f);
    TestEqual(TEXT("Daily supply"), Ram.Forage, 4);
    Ram.Decide(Seen, 9.f, false, true);
    Ram.Decide(Seen, .1f, false, false);
    TestEqual(TEXT("No second refill on same day"), Ram.Forage, 3);
    Seen.Day = 1;
    Ram.Decide(Seen, .1f, true, false);
    TestEqual(TEXT("Stale date does not refill"), Ram.Forage, 3);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinFoxTrail, "AshFarm.Fauna.FoxTrail",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinFoxTrail::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Fox;
    Fox.Species = "Fox";
    TestEqual(TEXT("No prey, no pursuit"), Fox.Decide(Seen, 1.f, true, false), 0.f);
    Seen.bPreyOutside = true;
    TestTrue(TEXT("Tracks exposed prey"), Fox.Decide(Seen, .1f, true, false) > 0.f);
    TestEqual(TEXT("Tracking"), Fox.Action, FName("Trail"));
    Fox.Decide(Seen, 1.f, false, true);
    TestEqual(TEXT("Investigates the trail"), Fox.Action, FName("Sniff"));
    Seen.bPreyOutside = false;
    TestTrue(TEXT("Abandons lost prey"), Fox.Decide(Seen, .1f, false, true) < 0.f);
    TestEqual(TEXT("Search progress cleared"), Fox.Hold, 0.f);
    Seen.bPreyOutside = true;
    Fox.Decide(Seen, 2.f, false, true);
    TestTrue(TEXT("Search is finite"), Fox.Decide(Seen, .1f, false, true) < 0.f);
    Fox.Decide(Seen, .1f, true, false);
    TestEqual(TEXT("Waits between searches"), Fox.Decide(Seen, 6.f, true, false), 0.f);
    TestTrue(TEXT("Ready after seven seconds"), Fox.Decide(Seen, 1.f, true, false) > 0.f);
    TestEqual(TEXT("Fox cannot graze"), Fox.Forage, 4);
    TestEqual(TEXT("Fox cannot cache seeds"), Fox.Cached, 0);
    return true;
}

#endif
