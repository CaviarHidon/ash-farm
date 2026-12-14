#if WITH_DEV_AUTOMATION_TESTS

#include "BasinEcology.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinClanSharing, "AshFarm.Fauna.ClanSharing",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinClanSharing::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Pup;
    Pup.Species = "Jerboa";
    const int32 Before = Pup.Forage;
    Pup.Follow(Seen, .1f, 0.f, 400.f, 0.f, "Watch", true, 0.f);
    TestEqual(TEXT("An empty den offers no seeds"), Pup.Action, FName("Rest"));
    TestTrue(TEXT("Catches up with the forager"), Pup.Follow(Seen, .1f, 0.f, 400.f, 1.f, "Gather", true, 1.f) > 0.f);
    TestEqual(TEXT("Out of formation"), Pup.Action, FName("Regroup"));
    const float Step = Pup.Follow(Seen, .5f, 340.f, 400.f, 1.f, "Feed", true, 2.f);
    TestTrue(TEXT("Stops just behind the guide"), FMath::IsNearlyEqual(340.f + Step*.5f, 348.f, .001f));
    Pup.Follow(Seen, 3.f, 348.f, 400.f, 1.f, "Feed", true, 5.f);
    TestEqual(TEXT("Imitates the adult"), Pup.Action, FName("Practice"));
    TestFalse(TEXT("Practice does not collect a seed"), Pup.bCarrying);
    TestEqual(TEXT("Practice leaves the patch intact"), Pup.Forage, Before);
    Seen.FamilyCache = 1;
    for (int32 Frame=0; Frame<3; ++Frame)
        Pup.Follow(Seen, .1f, 0.f, 400.f, 0.f, "Watch", true, 6.f + Frame*.1f);
    TestEqual(TEXT("Shares a parent's cache"), Pup.Action, FName("Share"));
    TestEqual(TEXT("Repeated sharing cannot create a deposit"), Pup.Cached, 0);
    TestEqual(TEXT("The family count is read only"), Seen.FamilyCache, 1);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinClanAlarm, "AshFarm.Fauna.ClanAlarm",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinClanAlarm::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Lamb, Digger;
    Lamb.Species = "Ram";
    Digger.Species = "Armadillo";
    Seen.bShadow = true;
    TestTrue(TEXT("Scared lamb reverses"), Lamb.Follow(Seen, .1f, 150.f, 600.f, 1.f, "Graze", true, 0.f) < 0.f);
    TestEqual(TEXT("Danger interrupts grazing"), Lamb.Action, FName("Flee"));
    Seen.bShadow = false;
    Lamb.Follow(Seen, 3.9f, 0.f, 600.f, 1.f, "Graze", true, 4.f);
    TestEqual(TEXT("Waits at home while alarm lasts"), Lamb.Action, FName("Rest"));
    TestTrue(TEXT("Rejoins after calm"), Lamb.Follow(Seen, .2f, 0.f, 600.f, 1.f, "Graze", true, 4.2f) > 0.f);
    Seen.bDisturbed = true;
    TestEqual(TEXT("Digger freezes"), Digger.Follow(Seen, .1f, 100.f, 500.f, 1.f, "Dig", true, 1.f), 0.f);
    TestEqual(TEXT("Juvenile tucks in"), Digger.Action, FName("Tuck"));
    Seen.Hazard = "Sandstorm";
    TestTrue(TEXT("Weather overrides tuck"), Digger.Follow(Seen, .1f, 100.f, 500.f, 1.f, "Dig", true, 2.f) < 0.f);
    TestEqual(TEXT("Retreat takes priority"), Digger.Action, FName("Retreat"));
    Digger.Follow(Seen, .1f, 0.f, 500.f, 1.f, "Dig", true, 3.f);
    TestEqual(TEXT("Stays under cover"), Digger.Action, FName("Hunker"));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinClanMawDefense, "AshFarm.Fauna.ClanMawDefense",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinClanMawDefense::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Calf, Guardian;
    Calf.Species = Guardian.Species = "Maw";
    for (const FName Signal : {FName("Challenge"), FName("Rush"), FName("Bellow")})
    {
        TestTrue(TEXT("Guardian moves out"), Guardian.Follow(Seen, .1f, 300.f, 900.f, .5f, Signal, false, 1.f) > 0.f);
        TestEqual(TEXT("The guard shields the den"), Guardian.Action, FName("Shield"));
        TestTrue(TEXT("Calf moves inward"), Calf.Follow(Seen, .1f, 300.f, 900.f, .5f, Signal, true, 1.f) < 0.f);
        TestEqual(TEXT("Calf escapes"), Calf.Action, FName("Flee"));
    }
    Seen.Hazard = "Radiation";
    Calf.Follow(Seen, .1f, 0.f, 900.f, .5f, "Patrol", true, 2.f);
    TestEqual(TEXT("Radiation keeps calves hidden"), Calf.Action, FName("Hide"));
    Guardian.Follow(Seen, .1f, 900.f, 900.f, .5f, "Patrol", false, 2.f);
    TestEqual(TEXT("Radiation mobilizes the guard"), Guardian.Action, FName("Shield"));
    Seen.Hazard = "AcidRain";
    TestTrue(TEXT("Rain forces guards back"), Guardian.Follow(Seen, .1f, 900.f, 900.f, .5f, "Rush", false, 3.f) < 0.f);
    TestEqual(TEXT("Withdrawal despite rush"), Guardian.Action, FName("Withdraw"));
    Calf.Follow(Seen, .1f, 0.f, 900.f, .5f, "Rush", true, 3.f);
    TestEqual(TEXT("Calf burrows"), Calf.Action, FName("Burrow"));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinClanFoxDen, "AshFarm.Fauna.ClanFoxDen",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinClanFoxDen::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Kit, Sentry;
    Kit.Species = Sentry.Species = "Fox";
    Seen.bPreyOutside = true;
    TestTrue(TEXT("Sentry stops near den despite active prey"),
        Sentry.Follow(Seen, .5f, 400.f, 600.f, 1.f, "Trail", false, 1.f) < 0.f);
    TestEqual(TEXT("Only the scout hunts"), Sentry.Action, FName("Nursery"));
    const float Speed = Kit.Follow(Seen, 2.f, 0.f, 600.f, 1.f, "Trail", true, 1.f);
    TestTrue(TEXT("Kit remains in the first quarter of the lane"), Speed > 0.f && 2.f*Speed < 150.f);
    TestEqual(TEXT("Kit plays while scout hunts"), Kit.Action, FName("Play"));
    Seen.Minute = 720;
    TestTrue(TEXT("Sentry comes home during daylight"),
        Sentry.Follow(Seen, .1f, 230.f, 600.f, 1.f, "Trail", false, 2.f) < 0.f);
    Kit.Follow(Seen, .1f, 0.f, 600.f, 1.f, "Trail", true, 2.f);
    TestEqual(TEXT("Kit rests by day"), Kit.Action, FName("Rest"));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinClanGrowth, "AshFarm.Fauna.ClanGrowth",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinClanGrowth::RunTest(const FString& Parameters)
{
    TestEqual(TEXT("Day one starts at authored size"), Basin::YoungScale(1), 1.f);
    TestEqual(TEXT("Pre-season values do not shrink young"), Basin::YoungScale(0), 1.f);
    for (int32 Day=2; Day<=7; ++Day)
        TestTrue(TEXT("Growth is linear each dawn"), FMath::IsNearlyEqual(
            Basin::YoungScale(Day)-Basin::YoungScale(Day-1), .015f, .00001f));
    TestTrue(TEXT("Six increments over seven days"), FMath::IsNearlyEqual(Basin::YoungScale(7), 1.09f, .00001f));
    TestEqual(TEXT("Growth is capped after day seven"), Basin::YoungScale(30), Basin::YoungScale(7));
    return true;
}

#endif
