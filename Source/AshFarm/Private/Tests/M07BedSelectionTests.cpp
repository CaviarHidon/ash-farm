#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "Tests/AutomationCommon.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "FarmPlayerController.h"
#include "PlantBed.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM07BedSelectionTrace, "AshFarm.M07.BedSelectionTrace",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FM07BedSelectionTrace::RunTest(const FString& Parameters)
{
    FTestWorldWrapper Fixture;
    if (!Fixture.CreateTestWorld(EWorldType::Game)) return false;
    UWorld* World = Fixture.GetTestWorld();
    UClass* BedClass = LoadClass<APlantBed>(nullptr, TEXT("/Game/0_/BPS/PlantBed.PlantBed_C"));
    if (!TestNotNull(TEXT("Main's bed Blueprint loads"), BedClass)) return false;
    APlantBed* Bed = World->SpawnActor<APlantBed>(BedClass, FVector(550, -160, 0), FRotator::ZeroRotator);
    AFarmPlayerController* Controller = World->SpawnActor<AFarmPlayerController>();
    if (!TestNotNull(TEXT("Bed spawned"), Bed) || !TestNotNull(TEXT("Controller spawned"), Controller)) return false;
    UBoxComponent* Box = Cast<UBoxComponent>(Bed->GetDefaultSubobjectByName(TEXT("CollisionBox")));
    if (!TestNotNull(TEXT("Existing bed query volume"), Box)) return false;
    const FCollisionResponseContainer OriginalChannels = Box->GetCollisionResponseToChannels();
    const ECollisionEnabled::Type OriginalMode = Box->GetCollisionEnabled();
    if (!Fixture.BeginPlayInTestWorld()) return false;
    FCollisionResponseContainer Expected = OriginalChannels;
    Expected.SetResponse(ECC_Visibility, ECR_Block);
    TestTrue(TEXT("Only visibility response changed"), Expected == Box->GetCollisionResponseToChannels());
    TestTrue(TEXT("Original collision mode preserved"), Box->GetCollisionEnabled() == OriginalMode);

    const FVector Center = Box->GetComponentLocation();
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(M07BedSelection), true);
    Query.AddIgnoredActor(Controller->GetPawn());
    const bool bHit = World->LineTraceSingleByChannel(Hit, Center + FVector(-300, 0, 500),
        Center, ECC_Visibility, Query);
    if (!TestTrue(TEXT("Top-down complex visibility ray blocks on the Blueprint bed"), bHit && Hit.GetActor() == Bed)) return false;
    TestTrue(TEXT("Controller selects the traced actor"), Controller->SelectFarmActor(Hit.GetActor()));
    TestTrue(TEXT("Clicked Blueprint bed becomes the upgrade target"), Controller->GetSelectedFarmActor() == Bed);
    return true;
}

#endif
