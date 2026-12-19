#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFarmTravelTest, "AshFarm.Travel.JetpackRoundTrip",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FFarmTravelTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    UWorld* World = Fixture.GetTestWorld();
    auto* Ground = World->SpawnActor<AActor>();
    auto* Box = NewObject<UBoxComponent>(Ground);
    Ground->SetRootComponent(Box);
    Box->InitBoxExtent(FVector(1500,1500,10));
    Box->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Box->SetWorldLocation(FVector(0,0,-10));
    Box->RegisterComponent();

    auto* Type = LoadClass<ACharacter>(nullptr,TEXT("/Game/TopDown/Blueprints/BP_TopDownCharacter.BP_TopDownCharacter_C"));
    if (!TestNotNull(TEXT("Main character"), Type)) return false;
    auto* Visitor = World->SpawnActor<ACharacter>(Type,FVector(0,0,98),FRotator::ZeroRotator);
    auto* PC = World->SpawnActor<AFarmPlayerController>();
    if (!Visitor || !PC || !Fixture.BeginPlayInTestWorld()) return false;
    PC->Possess(Visitor);
    PC->SetViewTarget(Visitor);
    // A controller without a LocalPlayer is not locally controlled, so the
    // component tick skips ControlledCharacterMove. Step the real flying and
    // falling solvers explicitly after the controller, once per time step.
    PC->SetActorTickEnabled(false);
    auto* Move = Visitor->GetCharacterMovement();
    auto Advance = [&](int Count)
    {
        for (int i=0; i<Count; ++i)
        {
            PC->Tick(.02f);
            Move->StartNewPhysics(.02f,0);
        }
    };
    Move->SetPlaneConstraintNormal(FVector::UpVector);
    Move->SetPlaneConstraintEnabled(true);
    Move->SetMovementMode(MOVE_Walking);
    const float Walk = Move->MaxWalkSpeed;
    const float Fly = Move->MaxFlySpeed;
    const float Brake = Move->BrakingDecelerationFlying;
    PC->ToggleJetpack();
    if (!TestTrue(TEXT("J enters exploration and enables collision-aware flight"),
        PC->Exploring() && PC->IsJetpackActive() && Move->IsFlying() && Visitor->GetActorEnableCollision())) return false;
    TestTrue(TEXT("Default second gear"), PC->GetJetpackGear()==2 && PC->GetJetpackCruiseMps()==16.f);
    TestFalse(TEXT("Click travel blocked while flying"), PC->SetFarmDestination(FVector(300,0,0)));
    Advance(28);
    const double Hover = Visitor->GetActorLocation().Z;
    TestTrue(TEXT("Hover above floor"), Hover>175. && Hover<220. && PC->GetJetpackAltitudeMeters()>.75f);
    PC->FarmFirstPerson();
    TestTrue(TEXT("Eye view remains airborne"), PC->IsFirstPerson() && PC->IsJetpackActive());
    PC->FarmFirstPerson();
    Advance(10);
    TestTrue(TEXT("Stable hover after camera changes"), FMath::Abs(Visitor->GetActorLocation().Z-Hover)<2.);
    PC->FarmExplore();
    TestTrue(TEXT("Exit to overhead releases gravity"), !PC->Exploring() && !PC->IsJetpackActive() &&
        Move->IsFalling() && !Move->bConstrainToPlane);
    Advance(6);
    TestTrue(TEXT("Gravity lowers the capsule"), Visitor->GetActorLocation().Z<Hover-2.);
    Advance(40);
    TestTrue(TEXT("Landing restores top-down plane"), Move->IsMovingOnGround() && Move->bConstrainToPlane);
    TestTrue(TEXT("Original movement restored"), Move->MaxWalkSpeed==Walk &&
        Move->MaxFlySpeed==Fly && Move->BrakingDecelerationFlying==Brake);
    return true;
}

#endif
