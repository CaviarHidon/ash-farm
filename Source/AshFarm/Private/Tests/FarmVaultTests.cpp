#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Tests/AutomationCommon.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFarmVaultTest, "AshFarm.Travel.VaultClearance",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FFarmVaultTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    auto* World=Fixture.GetTestWorld();
    auto Box=[World](FVector Point,FVector Half)
    {
        auto* Owner=World->SpawnActor<AActor>();
        auto* Part=NewObject<UBoxComponent>(Owner);
        Owner->SetRootComponent(Part);
        Part->InitBoxExtent(Half);
        Part->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Part->SetWorldLocation(Point);
        Part->RegisterComponent();
        return Part;
    };
    auto* Ground=Box({0,0,-10},{1500,1000,10});
    auto* Wall=Box({110,0,55},{18,165,55});
    const FVector Start(0,0,98);
    auto* Type=LoadClass<ACharacter>(nullptr,TEXT("/Game/TopDown/Blueprints/BP_TopDownCharacter.BP_TopDownCharacter_C"));
    if (!Type) return false;
    auto* Visitor=World->SpawnActor<ACharacter>(Type,Start,FRotator::ZeroRotator);
    auto* PC=World->SpawnActor<AFarmPlayerController>();
    if (!Visitor || !PC || !Fixture.BeginPlayInTestWorld()) return false;
    PC->Possess(Visitor);
    PC->SetViewTarget(Visitor);
    PC->SetActorTickEnabled(false);
    auto* M=Visitor->GetCharacterMovement();
    M->SetMovementMode(MOVE_Walking);
    TestFalse(TEXT("No traversal from the farm camera"),PC->CanVault());
    PC->FarmFirstPerson();
    TestTrue(TEXT("Clear parapet"),PC->CanVault());
    auto* Ceiling=Box({100,0,265},{170,200,10});
    TestFalse(TEXT("Head clearance required"),PC->TryVault());
    Ceiling->SetWorldLocation({1200,0,265});
    Ground->SetBoxExtent({115,1000,10});
    TestFalse(TEXT("Do not vault into a drop"),PC->TryVault());
    Ground->SetBoxExtent({1500,1000,10});
    Wall->SetBoxExtent({18,165,168});
    TestFalse(TEXT("Too tall"),PC->TryVault());
    Wall->SetBoxExtent({18,165,55});
    TestTrue(TEXT("Start"),PC->TryVault());
    PC->ToggleJetpack();
    TestFalse(TEXT("No mid-vault ignition"),PC->IsJetpackActive());
    PC->Tick(.16f);
    Ceiling->SetWorldLocation({110,0,286});
    for (int I=0;I<16 && PC->IsVaulting();++I) PC->Tick(.05f);
    TestTrue(TEXT("Obstacle added during transfer aborts without penetrating"),
        !PC->IsVaulting() && M->IsFalling() && Visitor->GetActorLocation().X<92.);
    Ceiling->SetWorldLocation({1200,0,265});
    Visitor->SetActorLocation(Start,false,nullptr,ETeleportType::TeleportPhysics);
    M->SetMovementMode(MOVE_Walking);
    TestTrue(TEXT("Restart after landing"),PC->TryVault());
    PC->Tick(1.f);
    TestTrue(TEXT("Even a long frame respects both corners"),
        Visitor->GetActorLocation().X>190. && !PC->IsVaulting() && M->IsFalling());
    for (int I=0;I<30;++I) M->StartNewPhysics(.02f,0);
    TestTrue(TEXT("Walk restored"),M->IsMovingOnGround() && Visitor->GetActorEnableCollision());
    Visitor->SetActorLocation(Start,false,nullptr,ETeleportType::TeleportPhysics);
    M->SetMovementMode(MOVE_Walking);
    Wall->SetWorldLocation({152,0,55});
    Wall->SetBoxExtent({60,165,55});
    TestTrue(TEXT("Can mantle a 120 cm platform when the far descent is obstructed"),PC->TryVault());
    PC->Tick(1.f);
    const FVector Top=Visitor->GetActorLocation();
    TestTrue(TEXT("Landed safely on the box"),Top.X>134. && Top.X<170. && Top.Z>200. && !PC->IsVaulting());
    return true;
}
#endif
