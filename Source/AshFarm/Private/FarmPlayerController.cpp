#include "FarmPlayerController.h"

#include "DrawDebugHelpers.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "FarmInteractable.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"

AFarmPlayerController::AFarmPlayerController()
{
    PrimaryActorTick.bCanEverTick = true;
    bShowMouseCursor = true;
    bEnableClickEvents = true;
}

void AFarmPlayerController::SetupInputComponent()
{
    Super::SetupInputComponent();
    if (!IsLocalPlayerController())
    {
        return;
    }

    UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent);
    UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer());
    if (!ensure(Input && Subsystem))
    {
        return;
    }

    FarmMapping = NewObject<UInputMappingContext>(this, TEXT("FarmInputMapping"));
    auto AddAction = [this](const TCHAR* Name, const FKey& Key) -> UInputAction*
    {
        UInputAction* Action = NewObject<UInputAction>(this, FName(Name));
        Action->ValueType = EInputActionValueType::Boolean;
        FarmMapping->MapKey(Action, Key);
        return Action;
    };

    SelectAction = AddAction(TEXT("FarmSelect"), EKeys::LeftMouseButton);
    ContextAction = AddAction(TEXT("FarmContext"), EKeys::RightMouseButton);
    InteractAction = AddAction(TEXT("FarmInteract"), EKeys::E);
    PanForwardAction = AddAction(TEXT("FarmPanForward"), EKeys::W);
    PanBackwardAction = AddAction(TEXT("FarmPanBackward"), EKeys::S);
    PanLeftAction = AddAction(TEXT("FarmPanLeft"), EKeys::A);
    PanRightAction = AddAction(TEXT("FarmPanRight"), EKeys::D);
    ZoomInAction = AddAction(TEXT("FarmZoomIn"), EKeys::MouseScrollUp);
    ZoomOutAction = AddAction(TEXT("FarmZoomOut"), EKeys::MouseScrollDown);

    Input->BindAction(SelectAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleSelect);
    Input->BindAction(ContextAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleContext);
    Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleInteract);
    Input->BindAction(PanForwardAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanForward);
    Input->BindAction(PanBackwardAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanBackward);
    Input->BindAction(PanLeftAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanLeft);
    Input->BindAction(PanRightAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanRight);
    Input->BindAction(ZoomInAction, ETriggerEvent::Started, this, &AFarmPlayerController::ZoomIn);
    Input->BindAction(ZoomOutAction, ETriggerEvent::Started, this, &AFarmPlayerController::ZoomOut);
    Subsystem->AddMappingContext(FarmMapping, 0);
}

bool AFarmPlayerController::TraceFarmActor(FHitResult& Hit) const
{
    FVector Origin;
    FVector Direction;
    if (!GetWorld() || !DeprojectMousePositionToWorld(Origin, Direction))
    {
        return false;
    }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FarmInteraction), true);
    Query.AddIgnoredActor(GetPawn());
    return GetWorld()->LineTraceSingleByChannel(Hit, Origin, Origin + Direction * 50000.0, ECC_Visibility, Query);
}

AActor* AFarmPlayerController::GetSelectedFarmActor() const
{
    AActor* Actor = SelectedActor.Get();
    return IsValid(Actor) && !Actor->IsActorBeingDestroyed() ? Actor : nullptr;
}

void AFarmPlayerController::ClearSelection()
{
    if (AActor* Previous = GetSelectedFarmActor())
    {
        IFarmInteractable::Execute_OnFarmDeselected(Previous, this);
    }
    SelectedActor.Reset();
}

bool AFarmPlayerController::SelectFarmActor(AActor* Actor)
{
    if (!IsValid(Actor) || Actor->IsActorBeingDestroyed()
        || Actor->GetWorld() != GetWorld()
        || !Actor->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
    {
        ClearSelection();
        return false;
    }
    if (GetSelectedFarmActor() == Actor)
    {
        return true;
    }
    ClearSelection();
    SelectedActor = Actor;
    IFarmInteractable::Execute_OnFarmSelected(Actor, this);
    return true;
}

bool AFarmPlayerController::InteractWithSelected()
{
    if (AActor* Actor = GetSelectedFarmActor())
    {
        IFarmInteractable::Execute_OnFarmInteracted(Actor, this);
        return true;
    }
    SelectedActor.Reset();
    return false;
}

void AFarmPlayerController::HandleSelect()
{
    FHitResult Hit;
    SelectFarmActor(TraceFarmActor(Hit) ? Hit.GetActor() : nullptr);
}

void AFarmPlayerController::HandleContext()
{
    FHitResult Hit;
    if (!TraceFarmActor(Hit))
    {
        return;
    }
    if (AActor* Actor = Hit.GetActor(); IsValid(Actor)
        && Actor->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
    {
        SelectFarmActor(Actor);
        InteractWithSelected();
    }
    else
    {
        SetFarmDestination(Hit.Location);
    }
}

bool AFarmPlayerController::SetFarmDestination(FVector Destination)
{
    if (!IsValid(GetPawn()) || Destination.ContainsNaN())
    {
        bMovingToDestination = false;
        return false;
    }
    MoveDestination = Destination;
    bMovingToDestination = true;
    return true;
}

void AFarmPlayerController::HandleInteract()
{
    InteractWithSelected();
}

void AFarmPlayerController::Pan(const FVector& Direction)
{
    bMovingToDestination = false;
    if (APawn* ControlledPawn = GetPawn())
    {
        ControlledPawn->AddMovementInput(Direction, 1.0f);
    }
}

void AFarmPlayerController::PanForward() { Pan(FVector::ForwardVector); }
void AFarmPlayerController::PanBackward() { Pan(-FVector::ForwardVector); }
void AFarmPlayerController::PanLeft() { Pan(-FVector::RightVector); }
void AFarmPlayerController::PanRight() { Pan(FVector::RightVector); }

void AFarmPlayerController::Zoom(float Delta)
{
    if (APawn* ControlledPawn = GetPawn())
    {
        if (USpringArmComponent* Boom = ControlledPawn->FindComponentByClass<USpringArmComponent>())
        {
            Boom->TargetArmLength = FMath::Clamp(Boom->TargetArmLength + Delta, 400.0f, 2000.0f);
        }
    }
}

void AFarmPlayerController::ZoomIn() { Zoom(-100.0f); }
void AFarmPlayerController::ZoomOut() { Zoom(100.0f); }

void AFarmPlayerController::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bMovingToDestination)
    {
        if (APawn* ControlledPawn = GetPawn())
        {
            FVector ToTarget = MoveDestination - ControlledPawn->GetActorLocation();
            ToTarget.Z = 0.0f;
            if (ToTarget.SizeSquared() <= FMath::Square(60.0f))
            {
                bMovingToDestination = false;
            }
            else
            {
                ControlledPawn->AddMovementInput(ToTarget.GetSafeNormal(), 1.0f);
            }
        }
        else
        {
            bMovingToDestination = false;
        }
    }
    if (AActor* Actor = GetSelectedFarmActor())
    {
        FVector Center, Extent;
        Actor->GetActorBounds(false, Center, Extent);
        DrawDebugBox(GetWorld(), Center, Extent + FVector(5.0f), FColor::Yellow, false, 0.0f, 0, 2.0f);
    }
    else
    {
        SelectedActor.Reset();
    }
}

void AFarmPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    ClearSelection();
    Super::EndPlay(EndPlayReason);
}
