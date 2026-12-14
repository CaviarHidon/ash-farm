#if WITH_DEV_AUTOMATION_TESTS

#include "BasinEcology.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinArmadilloDig, "AshFarm.Fauna.ArmadilloDig",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinArmadilloDig::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Digger;
    Digger.Species = "Armadillo";
    Seen.Minute = 584;
    TestTrue(TEXT("Still forages just before 09:45"), Digger.Decide(Seen, .1f, true, false) > 0.f);
    TestEqual(TEXT("Follows scent"), Digger.Action, FName("Sniff"));
    Digger.Decide(Seen, 4.25f, false, true);
    TestEqual(TEXT("Digging"), Digger.Action, FName("Dig"));
    TestEqual(TEXT("No food before digging finishes"), Digger.Forage, 4);
    Digger.Decide(Seen, .25f, false, true);
    TestEqual(TEXT("One portion after 4.5 seconds"), Digger.Forage, 3);
    TestFalse(TEXT("Does not carry a seed"), Digger.bCarrying);
    TestTrue(TEXT("Heads home even if still touching food"), Digger.Decide(Seen, 5.f, false, true) < 0.f);
    TestEqual(TEXT("No double consumption"), Digger.Forage, 3);
    Seen.Minute = 585;
    Digger.Decide(Seen, .1f, true, false);
    TestEqual(TEXT("Retires at 09:45"), Digger.Action, FName("Rest"));
    TestEqual(TEXT("No seed banked"), Digger.Cached, 0);
    Seen.Minute = 999;
    TestEqual(TEXT("Waits through midday"), Digger.Decide(Seen, 5.f, true, false), 0.f);
    Seen.Minute = 1000;
    TestTrue(TEXT("Resumes at 16:40"), Digger.Decide(Seen, .1f, true, false) > 0.f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinArmadilloTuck, "AshFarm.Fauna.ArmadilloTuck",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinArmadilloTuck::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Digger;
    Digger.Species = "Armadillo";
    Digger.Decide(Seen, 4.f, false, true);
    Seen.bDisturbed = true;
    TestEqual(TEXT("Freezes in the open"), Digger.Decide(Seen, 1.f, false, true), 0.f);
    TestEqual(TEXT("Hides within armour"), Digger.Action, FName("Tuck"));
    TestEqual(TEXT("Interrupted digging progress cleared"), Digger.Hold, 0.f);
    Seen.bDisturbed = false;
    Seen.bShadow = true;
    Digger.Decide(Seen, 5.f, false, true);
    Seen.bShadow = false;
    Digger.Decide(Seen, 3.75f, false, true);
    TestEqual(TEXT("Shadow renews the alarm"), Digger.Action, FName("Tuck"));
    Digger.Decide(Seen, .25f, false, true);
    TestEqual(TEXT("Four quiet seconds end the alarm"), Digger.Action, FName("Dig"));
    Seen.bDisturbed = true;
    Seen.Hazard = "Sandstorm";
    TestTrue(TEXT("Storm requires moving despite alarm"), Digger.Decide(Seen, 1.f, false, true) < 0.f);
    TestEqual(TEXT("Retreat overrides tuck"), Digger.Action, FName("Retreat"));
    Digger.Decide(Seen, .1f, true, false);
    TestEqual(TEXT("Shelters at home"), Digger.Action, FName("Hunker"));
    TestEqual(TEXT("Nothing eaten on either interruption"), Digger.Forage, 4);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinMawPatrol, "AshFarm.Fauna.MawPatrol",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinMawPatrol::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Maw;
    Maw.Species = "Maw";
    const float Outward = Maw.Patrol(Seen, .1f, 0.f, 1200.f);
    TestTrue(TEXT("Starts outbound"), Outward > 0.f);
    TestEqual(TEXT("Turns at the far end"), Maw.Patrol(Seen, .1f, 1200.f, 1200.f), -Outward);
    TestEqual(TEXT("Maintains inbound direction"), Maw.Patrol(Seen, .1f, 600.f, 1200.f), -Outward);
    Seen.VisitorRange = 1700.f;
    TestEqual(TEXT("Ordinary sight range excludes visitor"), Maw.Patrol(Seen, .1f, 0.f, 1200.f), Outward);
    Seen.Hazard = "Radiation";
    Seen.TargetMark = 1550.f;
    TestEqual(TEXT("Radiation extends detection"), Maw.Patrol(Seen, .1f, 300.f, 1200.f), 0.f);
    TestEqual(TEXT("Signals before moving"), Maw.Action, FName("Challenge"));
    TestEqual(TEXT("Destination clipped to path"), Maw.Quarry, 1200.f);
    Seen.Hazard = "AcidRain";
    TestTrue(TEXT("Rain interrupts challenge"), Maw.Patrol(Seen, .1f, 300.f, 1200.f) < 0.f);
    TestEqual(TEXT("Challenge timer cleared"), Maw.PhaseLeft, 0.f);
    TestEqual(TEXT("Stops at shelter"), Maw.Patrol(Seen, .1f, 0.f, 1200.f), 0.f);
    TestEqual(TEXT("Burrows"), Maw.Action, FName("Burrow"));
    Seen.Hazard = NAME_None;
    TestEqual(TEXT("Normal speed and range return"), Maw.Patrol(Seen, .1f, 0.f, 1200.f), Outward);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinMawCommitment, "AshFarm.Fauna.MawCommitment",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinMawCommitment::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Maw;
    Maw.Species = "Maw";
    Seen.VisitorRange = 500.f;
    Seen.TargetMark = 300.f;
    Maw.Patrol(Seen, .1f, 850.f, 1200.f);
    Seen.TargetMark = 1100.f;
    TestEqual(TEXT("Does not move during warning"), Maw.Patrol(Seen, 1.5f, 850.f, 1200.f), 0.f);
    TestTrue(TEXT("Rush targets earlier sighting"), Maw.Patrol(Seen, .4f, 850.f, 1200.f) < 0.f);
    TestEqual(TEXT("Committed phase"), Maw.Action, FName("Rush"));
    const float Speed = Maw.Patrol(Seen, .5f, 370.f, 1200.f);
    TestEqual(TEXT("Last step does not overshoot"), 370.f + Speed*.5f, 300.f);
    TestEqual(TEXT("Stops at the target"), Maw.Patrol(Seen, .1f, 300.f, 1200.f), 0.f);
    TestEqual(TEXT("Bellows on arrival"), Maw.Action, FName("Bellow"));
    Maw.Patrol(Seen, 1.5f, 300.f, 1200.f);
    TestEqual(TEXT("Recovery required"), Maw.Action, FName("Recover"));
    TestEqual(TEXT("No immediate second rush"), Maw.Patrol(Seen, 5.f, 300.f, 1200.f), 0.f);
    Seen.VisitorRange = MAX_flt;
    TestTrue(TEXT("Resumes patrol"), Maw.Patrol(Seen, 1.f, 300.f, 1200.f) > 0.f);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinVeilFlight, "AshFarm.Fauna.VeilFlight",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinVeilFlight::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Veil;
    Veil.Species = "Veil";
    const FVector2D Orbit = Veil.Air(Seen, .1f);
    TestEqual(TEXT("Orbits when undisturbed"), Veil.Action, FName("Orbit"));
    Seen.VisitorRange = 900.f;
    const FVector2D Signal = Veil.Air(Seen, .1f);
    TestTrue(TEXT("Rises and slows before swoop"), Signal.Y > Orbit.Y && Signal.X < Orbit.X);
    TestEqual(TEXT("Warning phase"), Veil.Action, FName("Resonate"));
    const FVector2D Dive = Veil.Air(Seen, 2.f);
    TestTrue(TEXT("Dive loses height and gains speed"), Dive.Y < 0. && Dive.X > Orbit.X);
    TestEqual(TEXT("Dive phase"), Veil.Action, FName("Swoop"));
    Veil.Air(Seen, 3.f);
    TestEqual(TEXT("Cannot immediately dive again"), Veil.Action, FName("Soar"));
    Seen.VisitorRange = MAX_flt;
    Seen.Hazard = "Radiation";
    Veil.Air(Seen, 9.f);
    TestEqual(TEXT("Radiation signals even without visitor"), Veil.Action, FName("Resonate"));
    Seen.Hazard = "Sandstorm";
    TestTrue(TEXT("Storm forces ascent"), Veil.Air(Seen, .1f).Y > Signal.Y);
    TestEqual(TEXT("Pending dive cancelled"), Veil.PhaseLeft, 0.f);
    Seen.Hazard = NAME_None;
    Veil.Air(Seen, .1f);
    TestEqual(TEXT("No stale dive after storm"), Veil.Action, FName("Orbit"));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinCraneAndMoth, "AshFarm.Fauna.CraneAndMoth",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinCraneAndMoth::RunTest(const FString& Parameters)
{
    Basin::FSenses Seen;
    Basin::FBehaviour Crane, Moth;
    Crane.Species = "Crane";
    Moth.Species = "Moth";
    Seen.Minute = 329;
    const auto Glide = Crane.Air(Seen, .1f);
    TestEqual(TEXT("Glides at night"), Crane.Action, FName("Glide"));
    Seen.Minute = 330;
    TestTrue(TEXT("Formation flies faster"), Crane.Air(Seen, .1f).X > Glide.X);
    TestEqual(TEXT("Dawn formation"), Crane.Action, FName("Formation"));
    Moth.Air(Seen, .1f);
    TestEqual(TEXT("Still luminous before 07:30"), Moth.Action, FName("Lure"));
    Seen.Minute = 450;
    Moth.Air(Seen, .1f);
    TestEqual(TEXT("Daytime hover"), Moth.Action, FName("Hover"));
    Seen.bShadow = true;
    TestTrue(TEXT("Crane climbs away"), Crane.Air(Seen, .1f).Y > Glide.Y);
    TestEqual(TEXT("Leaves formation"), Crane.Action, FName("BreakAway"));
    Moth.Air(Seen, .1f);
    TestEqual(TEXT("Shadow scatters moths"), Moth.Action, FName("Scatter"));
    Seen.Hazard = "AcidRain";
    TestTrue(TEXT("Rain forces moths down despite shadow"), Moth.Air(Seen, .1f).Y < 0.);
    TestEqual(TEXT("Folded wings"), Moth.Action, FName("Fold"));
    Seen.bShadow = false;
    Crane.Air(Seen, .1f);
    TestEqual(TEXT("Crane turns windward"), Crane.Action, FName("Windward"));
    Seen.Hazard = "Radiation";
    Moth.Air(Seen, .1f);
    TestEqual(TEXT("Daytime bloom"), Moth.Action, FName("Bloom"));
    Crane.Air(Seen, .1f);
    TestEqual(TEXT("Radiation breaks formation"), Crane.Action, FName("BreakAway"));
    return true;
}

#endif
