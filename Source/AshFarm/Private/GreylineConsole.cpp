#include "GreylineConsole.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/PointLight.h"
#include "EngineUtils.h"
#include "FarmGameMode.h"
#include "FarmDisaster.h"
#include "GameFramework/Pawn.h"
#include "FarmPlayerController.h"
#include "FarmSeason.h"
#include "FarmTerminal.h"
#include "NPCWork.h"
#include "PlantBed.h"
#include "PlantBase.h"

AGreylineConsole::AGreylineConsole()
{
    auto* Panel = CreateDefaultSubobject<UBoxComponent>(TEXT("UsePanel"));
    SetRootComponent(Panel);
    Panel->InitBoxExtent(FVector(42, 38, 44));
    Panel->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Panel->SetCollisionResponseToAllChannels(ECR_Ignore);
    Panel->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
    Panel->SetGenerateOverlapEvents(false);
    Panel->SetCanEverAffectNavigation(false);
}

bool AGreylineConsole::CanUse(const APlayerController* PC) const
{
    const APawn* Visitor = PC ? PC->GetPawn() : nullptr;
    return Visitor && FVector::DistSquared(Visitor->GetActorLocation(), GetActorLocation()) <= FMath::Square(460.);
}

void AGreylineConsole::OnFarmInteracted_Implementation(APlayerController* Controller)
{
    auto* PC = Cast<AFarmPlayerController>(Controller);
    if (PC && PC->Terminal && PC->GetSelectedFarmActor() == this && !PC->Terminal->Modal())
        PC->Terminal->SelectionChanged();
}

void AGreylineConsole::ToggleLights()
{
    if (!bResidence) return;
    bLit = !bLit;
    for (TActorIterator<APointLight> It(GetWorld()); It; ++It)
        if (It->ActorHasTag(TEXT("DwellingLamp")))
            It->GetLightComponent()->SetVisibility(bLit);
    for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
    {
        if (!It->ActorHasTag(TEXT("DwellingFixtures"))) continue;
        UStaticMeshComponent* Mesh=It->GetStaticMeshComponent();
        const int32 Bulb=Mesh->GetMaterialIndex("warm");
        const int32 Shade=Mesh->GetMaterialIndex("enamel");
        if (Bulb!=INDEX_NONE && Shade!=INDEX_NONE)
            Mesh->SetMaterial(Bulb,bLit ? nullptr : Mesh->GetMaterial(Shade));
    }
}

int32 AGreylineConsole::MinutesLeft() const
{
    const auto* S = GetWorld()->GetGameState<AFarmSeason>();
    return S && WakeAt ? FMath::Max(0, WakeAt - S->Day * 1440 - S->Minute) : 0;
}

bool AGreylineConsole::BeginRest()
{
    auto* S = GetWorld()->GetGameState<AFarmSeason>();
    auto* Mode = GetWorld()->GetAuthGameMode<AFarmGameMode>();
    auto* Hazards = GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    if (!bResidence || WakeAt || !Mode || !Mode->GetRate() || !S || !S->Result.IsNone()
        || (Hazards && !Hazards->GetActiveType().IsNone())
        || (S->Day == Mode->Deadline && S->Minute >= 1320)) return false;
    PreviousRate = Mode->GetRate();
    WakeAt = S->Day * 1440 + S->Minute + 120;
    S->Changed.AddUObject(this, &AGreylineConsole::CheckClock);
    // The whole world advances together, including plants, workers and midnight restocking.
    Mode->Speed(4);
    // A successful harvest can settle the season before the alarm rings.
    if (auto* Session=Cast<UGreylineInstance>(GetGameInstance())) Session->PreferredSpeed=PreviousRate;
    return true;
}

void AGreylineConsole::CheckClock()
{
    const auto* Mode = GetWorld()->GetAuthGameMode<AFarmGameMode>();
    const auto* Hazards = GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    if (!MinutesLeft() || !Mode || Mode->GetRate() != 4 || (Hazards && !Hazards->GetActiveType().IsNone()))
        EndRest();
}

void AGreylineConsole::EndRest()
{
    if (!WakeAt) return;
    WakeAt = 0;
    if (auto* S = GetWorld()->GetGameState<AFarmSeason>()) S->Changed.RemoveAll(this);
    auto* Mode = GetWorld()->GetAuthGameMode<AFarmGameMode>();
    if (Mode && Mode->GetRate() == 4) Mode->Speed(PreviousRate);
}

TArray<APlantBed*> AGreylineConsole::AvailableBeds(UWorld* World)
{
    TArray<APlantBed*> Beds;
    const auto* Dispatch = World->GetSubsystem<UFarmDispatch>();
    for (TActorIterator<APlantBed> It(World); It; ++It)
    {
        APlantBed* Bed = *It;
        if (!Bed->IsOperational() || !IsValid(Bed->CurrentPlant) || !Bed->CurrentPlant->IsMature()) continue;
        if (Dispatch && Dispatch->Queue.ContainsByPredicate(
            [Bed](const FWorkOrder& Order) { return Order.Bed.Get() == Bed; })) continue;
        Beds.Add(Bed);
    }
    Beds.Sort([](const APlantBed& A, const APlantBed& B) { return A.BedID < B.BedID; });
    return Beds;
}
