#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "AshFarmInventorySubsystem.h"
#include "BasinEcology.h"
#include "CombatTypes.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FCombatDefinitions,
    "AshFarm.Combat.ResourceDefinitions",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FCombatDefinitions::RunTest(const FString& Parameters)
{
    FAshFarmResourceDefinition Ammo;
    Ammo.ResourceId=TEXT("Ammo_556");
    Ammo.Category=TEXT("Combat");
    Ammo.DisplayName=FText::FromString(TEXT("5.56 弹药"));
    TestTrue(TEXT("Combat ammo definition has an ID"),!Ammo.ResourceId.IsNone());
    TestEqual(TEXT("Combat ammo category is stable"),Ammo.Category,FName(TEXT("Combat")));

    FCombatLootEntry Rifle;
    Rifle.ResourceId=TEXT("Weapon_Rifle");
    Rifle.Kind=ECombatLootKind::Weapon;
    Rifle.Quantity=1;
    TestEqual(TEXT("Rifle cache entry is one pickup"),Rifle.Quantity,1);
    TestEqual(TEXT("Rifle cache entry has weapon kind"),Rifle.Kind,ECombatLootKind::Weapon);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FCombatMawBehaviour,
    "AshFarm.Combat.MawWarningAndDamageWindow",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FCombatMawBehaviour::RunTest(const FString& Parameters)
{
    Basin::FBehaviour Maw;
    Maw.Species=TEXT("Maw");
    Basin::FSenses Seen;
    Seen.VisitorRange=500.f;
    Seen.TargetMark=300.f;
    Maw.Patrol(Seen,.1f,850.f,1200.f);
    TestEqual(TEXT("Maw warns before rushing"),Maw.Action,FName(TEXT("Challenge")));
    const float WarningMove=Maw.Patrol(Seen,1.5f,850.f,1200.f);
    TestEqual(TEXT("Warning phase holds position"),WarningMove,0.f);
    const float Rush=Maw.Patrol(Seen,.4f,850.f,1200.f);
    TestTrue(TEXT("Maw rushes only after warning"),Rush<0.f);
    TestEqual(TEXT("Rush state is explicit"),Maw.Action,FName(TEXT("Rush")));
    return true;
}

#endif
