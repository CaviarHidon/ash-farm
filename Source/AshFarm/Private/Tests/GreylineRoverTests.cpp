#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Camera/CameraTypes.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GreylineRover.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRoverRoundTrip, "AshFarm.Rover.RoundTrip",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRoverRoundTrip::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    UWorld* World = Fixture.GetTestWorld();
    auto Obstacle = [World](FVector Centre, FVector Extent)
    {
        auto* Actor = World->SpawnActor<AActor>();
        auto* Box = NewObject<UBoxComponent>(Actor);
        Actor->SetRootComponent(Box);
        Box->InitBoxExtent(Extent);
        Box->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Box->SetWorldLocation(Centre);
        Box->RegisterComponent();
        return Box;
    };
    Obstacle(FVector(4500,0,-10), FVector(1400,3000,10));
    auto* Wall = Obstacle(FVector(5200,450,150), FVector(10,600,150));
    auto* Type = LoadClass<ACharacter>(nullptr,TEXT("/Game/TopDown/Blueprints/BP_TopDownCharacter.BP_TopDownCharacter_C"));
    if (!TestNotNull(TEXT("Main character"), Type)) return false;
    auto* Visitor = World->SpawnActor<ACharacter>(Type, FVector(4200,650,100), FRotator::ZeroRotator);
    auto* PC = World->SpawnActor<AFarmPlayerController>();
    if (!Visitor || !PC || !Fixture.BeginPlayInTestWorld()) return false;
    PC->Possess(Visitor);
    PC->SetViewTarget(Visitor);
    Visitor->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    auto* Car = AGreylineRover::Install(World);
    if (!TestNotNull(TEXT("Vehicle in bay"), Car)) return false;
    TestTrue(TEXT("Only one vehicle"), Car==AGreylineRover::Install(World));
    PC->RegisterRover(Car);
    if (!TestTrue(TEXT("Access from footpath"), PC->CanEnterRover())) return false;
    PC->ToggleRover();
    TestTrue(TEXT("Drive without changing pawn"), PC->IsDriving() && PC->GetPawn()==Visitor && PC->GetViewTarget()==Car);
    TestTrue(TEXT("Walking collision disabled"), !Visitor->GetActorEnableCollision() && Visitor->IsHidden());
    TestFalse(TEXT("Reject on-foot destination"), PC->SetFarmDestination(FVector::ZeroVector));
    PC->FarmFirstPerson();
    FMinimalViewInfo Camera;
    Car->CalcCamera(0.f, Camera);
    TestTrue(TEXT("Cabin at seat"), PC->IsFirstPerson() && Camera.Location.Equals(FVector(4201,414,150),1.));
    PC->FarmExplore();
    TestFalse(TEXT("Chase view"), PC->IsFirstPerson());
    auto Run = [Car](int Ticks, float Throttle, float Steer=0.f, bool Brake=false)
    {
        for (int i=0; i<Ticks; ++i) Car->Drive(1.f/60.f, Throttle, Steer, Brake);
    };
    Run(60,1.f);
    TestTrue(TEXT("Accelerate"), Car->GetActorLocation().X > 4400 && PC->GetRoverSpeedKmh()>14.f);
    PC->ToggleRover();
    TestTrue(TEXT("Stay inside while moving"), PC->IsDriving());
    Run(120,1.f);
    const double Stop = Car->GetActorLocation().X;
    TestTrue(TEXT("Sweep stops at thin wall"), Stop>4970 && Stop<=5008.1 && Car->SpeedKmh()==0.f);
    Run(45,-1.f);
    TestTrue(TEXT("Reverse away from wall"), PC->GetRoverSpeedKmh()<0.f && Car->GetActorLocation().X<Stop-100);
    Run(20,0.f,0.f,true);
    TestEqual(TEXT("Brake stops completely"), Car->SpeedKmh(),0.f);
    Wall->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Run(180,1.f);
    TestTrue(TEXT("Stop before front tyres leave the road"), Car->GetActorLocation().X>5750 && Car->GetActorLocation().X<=5784.1 && Car->SpeedKmh()==0.f);
    Run(60,-1.f,1.f);
    TestTrue(TEXT("Reverse steering"), Car->GetActorRotation().Yaw < -10.);
    Run(30,0.f,0.f,true);
    TestTrue(TEXT("Player follows car"), FVector::Dist(Car->GetActorLocation(),Visitor->GetActorLocation())<105.);
    PC->ToggleRover();
    TestTrue(TEXT("Return to farm"), !PC->IsDriving() && PC->GetViewTarget()==Visitor && !PC->Exploring() && PC->bShowMouseCursor);
    TestTrue(TEXT("Resume walking"), Visitor->GetCharacterMovement()->IsMovingOnGround() &&
        Visitor->GetActorEnableCollision() && !Visitor->IsHidden() && PC->CanEnterRover());
    PC->FarmFirstPerson();
    PC->ToggleRover();
    TestTrue(TEXT("Enter cabin from eye view"), PC->IsDriving() && PC->IsFirstPerson());
    PC->FarmExplore();
    PC->ToggleRover();
    TestTrue(TEXT("Return to eye view"), !PC->IsDriving() && PC->IsFirstPerson() && !PC->bShowMouseCursor);
    return true;
}

#endif
