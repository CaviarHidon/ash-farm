#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GreylineRover.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGreylineMotorPoolTest,"AshFarm.Rover.MotorPool",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FGreylineMotorPoolTest::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    auto* World=Fixture.GetTestWorld();
    auto Box=[&](FVector Point,FVector Extent)
    {
        auto* Owner=World->SpawnActor<AActor>();
        auto* Slab=NewObject<UBoxComponent>(Owner);
        Owner->SetRootComponent(Slab);
        Slab->InitBoxExtent(Extent);
        Slab->SetCollisionProfileName(TEXT("BlockAllDynamic"));
        Slab->SetWorldLocation(Point);
        Slab->RegisterComponent();
    };
    Box(FVector(0,0,-10),FVector(8500,8500,10));
    Box(FVector(2950,0,3200),FVector(10,7000,3200));
    auto* Pilot=World->SpawnActor<ACharacter>(FVector(0,400,97),FRotator::ZeroRotator);
    auto* PC=World->SpawnActor<AFarmPlayerController>();
    if (!Pilot || !PC || !Fixture.BeginPlayInTestWorld()) return false;
    PC->Possess(Pilot);
    PC->RegisterRover(AGreylineRover::Install(World));
    auto* Bike=AGreylineRover::SpawnAt(World,EGreylineDrive::Bike,FVector(0,-1800,0),0);
    auto* Tank=AGreylineRover::SpawnAt(World,EGreylineDrive::Tank,FVector::ZeroVector,0);
    auto* Plane=AGreylineRover::SpawnAt(World,EGreylineDrive::VTOL,FVector(0,1800,0),0);
    if (!TestNotNull(TEXT("Bike"),Bike) || !TestNotNull(TEXT("Tank"),Tank) || !TestNotNull(TEXT("VTOL"),Plane)) return false;
    TestNull(TEXT("Do not park through wall"),AGreylineRover::SpawnAt(World,EGreylineDrive::Bike,FVector(2950,0,0),0));
    auto Board=[&](AGreylineRover* Vehicle,float Side)
    {
        Pilot->SetActorLocation(Vehicle->GetActorLocation()+FVector(0,Side,97),false,nullptr,ETeleportType::TeleportPhysics);
        Pilot->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        PC->ToggleRover();
        return TestTrue(TEXT("G boards nearest clear vehicle"),PC->IsDriving() && PC->GetRover()==Vehicle);
    };
    auto Run=[](AGreylineRover* Vehicle,int Frames,float Forward,float Turn,bool Brake)
    {
        for (int I=0;I<Frames;++I) Vehicle->Drive(1.f/60.f,Forward,Turn,Brake);
    };
    if (!Board(Bike,129)) return false;
    Bike->SetFlightAndFire(1,true);
    Run(Bike,90,1,0,false);
    TestTrue(TEXT("Fast unarmed motorcycle"),Bike->SpeedKmh()>40.f && Bike->GetShotsFired()==0);
    PC->ToggleRover();
    TestTrue(TEXT("Stay seated at speed"),PC->IsDriving());
    Run(Bike,66,0,0,true);
    PC->ToggleRover();
    if (!TestFalse(TEXT("Bike dismount"),PC->IsDriving())) return false;
    if (!Board(Tank,225)) return false;
    Tank->SetFlightAndFire(0,true);
    Run(Tank,120,0,1,false);
    TestTrue(TEXT("Turn on tracks"),Tank->GetActorRotation().Yaw>95 && Tank->GetActorLocation().Size2D()<1);
    TestEqual(TEXT("Cannon reload"),Tank->GetShotsFired(),2);
    PC->ToggleRover();
    if (!TestFalse(TEXT("Tank dismount"),PC->IsDriving())) return false;
    if (!Board(Plane,350)) return false;
    Plane->SetFlightAndFire(1,true);
    Run(Plane,90,1,0,false);
    TestTrue(TEXT("Climb and rapid fire"),Plane->GetHeightMeters()>18 && Plane->GetShotsFired()>=10);
    Plane->SetFlightAndFire(0,false);
    Run(Plane,90,1,0,false);
    TestTrue(TEXT("Swept flight stops at wall"),Plane->GetActorLocation().X<2670 && Plane->GetActorLocation().X>2550);
    PC->ToggleRover();
    TestTrue(TEXT("Pilot cannot leave a hovering aircraft"),PC->IsDriving());
    Plane->SetFlightAndFire(-1,false);
    Run(Plane,205,0,0,true);
    TestTrue(TEXT("VTOL landing"),Plane->GetHeightMeters()<.05f);
    PC->ToggleRover();
    TestTrue(TEXT("Safe pilot return"),!PC->IsDriving() && Pilot->GetActorEnableCollision() && !Pilot->IsHidden());
    return true;
}
#endif
