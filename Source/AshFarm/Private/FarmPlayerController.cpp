#include "FarmPlayerController.h"
#include "SeedLab.h"
#include "FarmTerminal.h"
#include "FarmDisaster.h"

void AFarmPlayerController::FarmDisaster(FName Type, int32 Minutes)
{
#if !UE_BUILD_SHIPPING
    auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    if (!Hazards) return;
    if (Type=="End") Hazards->EndDisaster();
    else if (!Hazards->Trigger(Type, Minutes) && Terminal)
        Terminal->Notify(Hazards->GetLastMessage());
#endif
}

void AFarmPlayerController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalPlayerController() || !GetLocalPlayer()) return;
    auto* Type = LoadClass<UFarmTerminal>(nullptr, TEXT("/Game/0_/UI/WBP_Greyline.WBP_Greyline_C"));
    if (!Type) return;
    Terminal = CreateWidget<UFarmTerminal>(this, Type);
    if (Terminal)
    {
        Terminal->AddToViewport();
        Terminal->ActivateWidget();
        SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
    }
}

void AFarmPlayerController::OpenInventory()
{
    if (Terminal && !bBuildMode) Terminal->Command("Stock");
}

#include "DrawDebugHelpers.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "FarmInteractable.h"
#include "GreylineConsole.h"
#include "FarmEventHUD.h"
#include "FarmBuildingSubsystem.h"
#include "FarmBuilding.h"
#include "PlantBed.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/MeshComponent.h"
#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "Engine/Engine.h"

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
    BuildAction = AddAction(TEXT("FarmBuild"), EKeys::B);
    UpgradeAction = AddAction(TEXT("FarmUpgrade"), EKeys::U);
    CancelBuildAction = AddAction(TEXT("FarmCancelBuild"), EKeys::Escape);
    ExploreAction = AddAction(TEXT("FarmExploreView"), EKeys::V);

    Input->BindAction(SelectAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleSelect);
    Input->BindAction(ContextAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleContext);
    Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleInteract);
    Input->BindAction(PanForwardAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanForward);
    Input->BindAction(PanBackwardAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanBackward);
    Input->BindAction(PanLeftAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanLeft);
    Input->BindAction(PanRightAction, ETriggerEvent::Triggered, this, &AFarmPlayerController::PanRight);
    Input->BindAction(ZoomInAction, ETriggerEvent::Started, this, &AFarmPlayerController::ZoomIn);
    Input->BindAction(ZoomOutAction, ETriggerEvent::Started, this, &AFarmPlayerController::ZoomOut);
    Input->BindAction(BuildAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleBuild);
    Input->BindAction(UpgradeAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleUpgrade);
    Input->BindAction(CancelBuildAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleCancelBuild);
    Input->BindAction(ExploreAction, ETriggerEvent::Started, this, &AFarmPlayerController::FarmExplore);
    Input->BindAction(AddAction(TEXT("FarmFirstPersonView"), EKeys::F), ETriggerEvent::Started, this, &AFarmPlayerController::FarmFirstPerson);
    Input->BindAction(AddAction(TEXT("FarmInventory"), EKeys::I), ETriggerEvent::Started, this, &AFarmPlayerController::OpenInventory);
    Subsystem->AddMappingContext(FarmMapping, 0);
}

bool AFarmPlayerController::TraceFarmActor(FHitResult& Hit) const
{
    FVector Origin;
    FVector Direction;
    if (!GetWorld()) return false;
    if (bFirstPerson)
    {
        if (GetViewTarget() != GetPawn()) return false;
        FRotator Look;
        GetPlayerViewPoint(Origin, Look);
        Direction = Look.Vector();
    }
    else if (!DeprojectMousePositionToWorld(Origin, Direction))
    {
        return false;
    }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FarmInteraction), true);
    Query.AddIgnoredActor(GetPawn());
    const double Reach = bFirstPerson && !bBuildMode ? 450.0 : 50000.0;
    return GetWorld()->LineTraceSingleByChannel(Hit, Origin, Origin + Direction * Reach, ECC_Visibility, Query);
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
    if (Terminal && !Terminal->Modal() && Terminal->GetPage() == "Inspect") Terminal->SelectionChanged();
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
        if (Terminal) Terminal->SelectionChanged();
        return true;
    }
    ClearSelection();
    SelectedActor = Actor;
    IFarmInteractable::Execute_OnFarmSelected(Actor, this);
    if (Terminal) Terminal->SelectionChanged();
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
    if (Terminal && !Terminal->Modal() && Terminal->GetPage() == "Inspect") Terminal->SelectionChanged();
    return false;
}

void AFarmPlayerController::HandleSelect()
{
    if (bFirstPerson && Terminal && Terminal->GetPage()=="Inspect")
    {
        ClearSelection();
        return;
    }
    FHitResult Hit;
    if (bBuildMode)
    {
        if (bBuildPreviewValid && TraceFarmActor(Hit) && Hit.GetActor()
            && Hit.GetActor()->ActorHasTag(TEXT("FarmGround")))
        {
            if (bDelegateBuild && Terminal)
            {
                auto* D=GetWorld()->GetSubsystem<UFarmDispatch>();
                Terminal->Notify(D && D->Submit(BuildRecipeId,nullptr,Hit.Location)?TEXT("施工单已创建"):TEXT("工地不可用"));
            }
            else BuildAt(Hit.Location, BuildRecipeId);
        }
        CancelBuildMode();
        return;
    }
    SelectFarmActor(TraceFarmActor(Hit) ? Hit.GetActor() : nullptr);
}

void AFarmPlayerController::HandleContext()
{
    if (bBuildMode)
    {
        CancelBuildMode();
        return;
    }
    if (bFirstPerson)
    {
        HandleInteract();
        return;
    }
    FHitResult Hit;
    if (!TraceFarmActor(Hit)) return;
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
    if (bFirstPerson)
    {
        if (bBuildMode || (Terminal && Terminal->Modal())) return;
        if (!Terminal || Terminal->GetPage().IsNone())
        {
            FHitResult Hit;
            if (!SelectFarmActor(TraceFarmActor(Hit) ? Hit.GetActor() : nullptr)) return;
        }
    }
    InteractWithSelected();
}

AFarmBuilding* AFarmPlayerController::BuildAt(FVector Location, FName RecipeId)
{
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    return Buildings ? Buildings->Build(RecipeId, Location) : nullptr;
}

bool AFarmPlayerController::UpgradeSelectedBed()
{
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    APlantBed* Bed = Cast<APlantBed>(GetSelectedFarmActor());
    return Buildings && Bed && Buildings->InstallGreenhouse(Bed);
}

void AFarmPlayerController::HandleBuild()
{
    if (bBuildMode)
    {
        CancelBuildMode();
        return;
    }
    if (bFirstPerson && Terminal && Terminal->GetPage()=="Inspect") ClearSelection();
    bBuildMode = true;
    BuildRecipeId = TEXT("Shelter");
}

void AFarmPlayerController::HandleCancelBuild()
{
    if (bBuildMode) CancelBuildMode();
    else if (Terminal) Terminal->Command("Close");
}

void AFarmPlayerController::CancelBuildMode()
{
    bBuildMode = false;
    bDelegateBuild=false;
    bBuildPreviewValid = false;
    if (GEngine) GEngine->AddOnScreenDebugMessage(9021, 1.5f, FColor::Silver, TEXT("已退出建造预览"));
}

void AFarmPlayerController::UpdateBuildPreview()
{
    FHitResult Hit;
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    bBuildPreviewValid = false;
    if (!Buildings || !TraceFarmActor(Hit) || !Hit.GetActor() || !Hit.GetActor()->ActorHasTag(TEXT("FarmGround"))) return;
    const FVector Extent = Buildings->GetPreviewExtent(BuildRecipeId);
    if (Extent.IsNearlyZero()) return;
    BuildPreviewLocation = Hit.Location;
    bBuildPreviewValid = Buildings->CanBuild(BuildRecipeId, BuildPreviewLocation);
    const FColor Color = bBuildPreviewValid ? FColor::Green : FColor::Red;
    DrawDebugBox(GetWorld(), BuildPreviewLocation + FVector(0.0f, 0.0f, Extent.Z), Extent, Color, false, 0.0f, 0, 3.0f);
    if (GEngine) GEngine->AddOnScreenDebugMessage(9021, 0.0f, Color,
        bBuildPreviewValid ? TEXT("Shelter 建造预览：可建；左键确认，右键或 Esc 取消") : TEXT("Shelter 建造预览：资源不足或位置无效"));
}

void AFarmPlayerController::HandleUpgrade()
{
    UpgradeSelectedBed();
}

void AFarmPlayerController::Pan(const FVector& Direction)
{
    if (bFirstPerson && Terminal && !Terminal->GetPage().IsNone()) return;
    bMovingToDestination = false;
    if (APawn* ControlledPawn = GetPawn())
    {
        const USpringArmComponent* Boom = ExploreArm.Get();
        const FVector Travel = Boom
            ? FRotator(0., Boom->GetComponentRotation().Yaw, 0.).RotateVector(Direction)
            : Direction;
        ControlledPawn->AddMovementInput(Travel, 1.0f);
    }
}

void AFarmPlayerController::PanForward() { Pan(FVector::ForwardVector); }
void AFarmPlayerController::PanBackward() { Pan(-FVector::ForwardVector); }
void AFarmPlayerController::PanLeft() { Pan(-FVector::RightVector); }
void AFarmPlayerController::PanRight() { Pan(FVector::RightVector); }

void AFarmPlayerController::Zoom(float Delta)
{
    if (bFirstPerson) return;
    if (APawn* ControlledPawn = GetPawn())
    {
        if (USpringArmComponent* Boom = ControlledPawn->FindComponentByClass<USpringArmComponent>())
        {
            Boom->TargetArmLength = Boom == ExploreArm.Get()
                ? FMath::Clamp(Boom->TargetArmLength + Delta, 130.0f, 600.0f)
                : FMath::Clamp(Boom->TargetArmLength + Delta, 400.0f, 5500.0f);
        }
    }
}

void AFarmPlayerController::ZoomIn() { Zoom(-100.0f); }
void AFarmPlayerController::ZoomOut() { Zoom(100.0f); }

void AFarmPlayerController::RestoreFarmView()
{
    LeaveFirstPerson();
    if (UCameraComponent* Camera = ExploreCamera.Get())
    {
        Camera->SetFieldOfView(SavedFov);
    }
    ExploreCamera.Reset();
    if (USpringArmComponent* Boom = ExploreArm.Get())
    {
        Boom->SetUsingAbsoluteRotation(bSavedAbsoluteRotation);
        Boom->SetRelativeRotation(SavedArmRotation);
        Boom->TargetArmLength = SavedArmLength;
        Boom->TargetOffset = SavedTargetOffset;
        Boom->SocketOffset = SavedSocketOffset;
        Boom->bDoCollisionTest = bSavedCollisionTest;
        Boom->bUsePawnControlRotation = bSavedUsePawnRotation;
    }
    ExploreArm.Reset();
    if (Terminal) Terminal->Refresh();
}

void AFarmPlayerController::FarmExplore()
{
    if (bFirstPerson)
    {
        LeaveFirstPerson();
        SetShoulderView(ShoulderDistance);
        if (Terminal) Terminal->Refresh();
        return;
    }
    if (ExploreArm.IsValid())
    {
        RestoreFarmView();
        return;
    }
    USpringArmComponent* Boom = GetPawn() ? GetPawn()->FindComponentByClass<USpringArmComponent>() : nullptr;
    if (!Boom) return;
    ExploreArm = Boom;
    if (Terminal) Terminal->Refresh();
    SavedArmRotation = Boom->GetRelativeRotation();
    SavedArmLength = Boom->TargetArmLength;
    SavedTargetOffset = Boom->TargetOffset;
    SavedSocketOffset = Boom->SocketOffset;
    bSavedCollisionTest = Boom->bDoCollisionTest;
    bSavedAbsoluteRotation = Boom->IsUsingAbsoluteRotation();
    bSavedUsePawnRotation = Boom->bUsePawnControlRotation;
    Boom->bUsePawnControlRotation = false;
    Boom->SetUsingAbsoluteRotation(true);
    SetShoulderView(325.f);
    // Face the break in the viaduct. The map's north is world +X.
    Boom->SetWorldRotation(FRotator(-7., 0., 0.));
    if (UCameraComponent* Camera = GetPawn()->FindComponentByClass<UCameraComponent>())
    {
        ExploreCamera = Camera;
        SavedFov = Camera->FieldOfView;
        Camera->SetFieldOfView(90.f);
    }
}

void AFarmPlayerController::SetShoulderView(float Distance)
{
    if (USpringArmComponent* Boom = ExploreArm.Get())
    {
        Boom->bDoCollisionTest = true;
        Boom->TargetArmLength = Distance;
        Boom->TargetOffset = FVector(0., 0., 96.);
        Boom->SocketOffset = FVector(0., 44., 0.);
        FRotator Look = Boom->GetComponentRotation();
        Look.Pitch = FMath::Clamp(Look.Pitch, -72., 57.);
        Boom->SetWorldRotation(Look);
    }
}

void AFarmPlayerController::FarmFirstPerson()
{
    if (bFirstPerson)
    {
        if (bReturnToShoulder) FarmExplore();
        else RestoreFarmView();
        return;
    }
    APawn* Visitor = GetPawn();
    if (!Visitor || (Terminal && Terminal->Modal()) || !Visitor->FindComponentByClass<UCameraComponent>()) return;
    bReturnToShoulder = Exploring();
    if (!bReturnToShoulder) FarmExplore();
    USpringArmComponent* Boom = ExploreArm.Get();
    if (!Boom || Boom->GetOwner() != Visitor) return;
    bMovingToDestination = false;
    ClearSelection();
    bFirstPerson = true;
    ShoulderDistance = Boom->TargetArmLength;
    bSavedCameraLag = Boom->bEnableCameraLag;
    bSavedRotationLag = Boom->bEnableCameraRotationLag;
    Boom->bEnableCameraLag = false;
    Boom->bEnableCameraRotationLag = false;
    Boom->bDoCollisionTest = false;
    Boom->TargetArmLength = 0.f;
    // The pawn's 96 cm half-height capsule protects the camera at 1.64 m.
    // World-space offset keeps the eye still while the walk animation cycles.
    Boom->TargetOffset = FVector(0., 0., 68.);
    Boom->SocketOffset = FVector::ZeroVector;
    if (!bReturnToShoulder)
        Boom->SetWorldRotation(FRotator(-5., Visitor->GetActorRotation().Yaw, 0.));

    // Keep the body for external views and shadows without looking through its head.
    TInlineComponentArray<UMeshComponent*> Meshes(Visitor);
    for (UMeshComponent* Mesh : Meshes)
    {
        if (Mesh->FirstPersonPrimitiveType != EFirstPersonPrimitiveType::None) continue;
        Mesh->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::WorldSpaceRepresentation);
        WorldMeshes.Add(Mesh);
    }
    if (auto* Movement = Visitor->FindComponentByClass<UCharacterMovementComponent>())
    {
        WalkingMovement = Movement;
        SavedWalkSpeed = Movement->MaxWalkSpeed;
        Movement->MaxWalkSpeed = FMath::Min(SavedWalkSpeed, 320.f);
    }
    SyncFirstPersonInput();
    if (Terminal) Terminal->Refresh();
}

void AFarmPlayerController::LeaveFirstPerson()
{
    if (!bFirstPerson) return;
    bFirstPerson = false;
    AimHint = NAME_None;
    NextAimCheck = 0.;
    if (USpringArmComponent* Boom = ExploreArm.Get())
    {
        Boom->bEnableCameraLag = bSavedCameraLag;
        Boom->bEnableCameraRotationLag = bSavedRotationLag;
    }
    for (auto& Mesh : WorldMeshes)
        if (Mesh.IsValid()) Mesh->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::None);
    WorldMeshes.Reset();
    if (WalkingMovement.IsValid()) WalkingMovement->MaxWalkSpeed = SavedWalkSpeed;
    WalkingMovement.Reset();
    SyncFirstPersonInput();
}

void AFarmPlayerController::SyncFirstPersonInput()
{
    // Inspect is non-modal but its plant and pump controls still need a pointer.
    const bool bCapture = bFirstPerson && (!Terminal || Terminal->GetPage().IsNone());
    if (bLookingWithMouse == bCapture) return;
    bLookingWithMouse = bCapture;
    SetShowMouseCursor(!bCapture);
    if (bCapture) SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
    else if (!Terminal || !Terminal->Modal())
        SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
}

void AFarmPlayerController::UpdateExploreView(float DeltaSeconds)
{
    if (!IsLocalPlayerController()) return;
    USpringArmComponent* Boom = ExploreArm.Get();
    if (!Boom) return;
    if (Boom->GetOwner() != GetPawn())
    {
        RestoreFarmView();
        return;
    }
    float DX = 0.f, DY = 0.f;
    if (bLookingWithMouse || IsInputKeyDown(EKeys::MiddleMouseButton)) GetInputMouseDelta(DX, DY);
    const int32 Yaw = IsInputKeyDown(EKeys::Right) - IsInputKeyDown(EKeys::Left);
    const int32 Pitch = IsInputKeyDown(EKeys::Up) - IsInputKeyDown(EKeys::Down);
    FRotator Look = Boom->GetComponentRotation();
    // Mouse deltas already include the project's 0.07 axis sensitivity.
    const double MouseScale = bFirstPerson ? .8 : .23;
    Look.Yaw += 105. * Yaw * DeltaSeconds + DX * MouseScale;
    Look.Pitch = FMath::Clamp(Look.Pitch + 65. * Pitch * DeltaSeconds + DY * MouseScale,
        bFirstPerson ? -85. : -72., bFirstPerson ? 85. : 57.);
    Boom->SetWorldRotation(Look);
}

void AFarmPlayerController::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bFirstPerson)
    {
        if (!ExploreArm.IsValid() || ExploreArm->GetOwner() != GetPawn()) RestoreFarmView();
        SyncFirstPersonInput();
        if (Terminal && !Terminal->GetPage().IsNone()) return;
    }
    if (Terminal && Terminal->Modal()) return;
    UpdateExploreView(DeltaSeconds);
    // Only redraw the prompt when the target changes. Interaction itself
    // always uses a fresh trace at the instant E is pressed.
    if (bFirstPerson && Terminal && GetWorld()->GetRealTimeSeconds()>=NextAimCheck)
    {
        NextAimCheck=GetWorld()->GetRealTimeSeconds()+.10;
        FHitResult Hit;
        AActor* Focus = !bBuildMode && TraceFarmActor(Hit) ? Hit.GetActor() : nullptr;
        FName Hint;
        if (const auto* Lab=Cast<ASeedLab>(Focus))
        {
            if (Lab->CanUse(this)) Hint=Lab->SiteIndex>=0?"Sample":Lab->bHatch?"Hatch":"Lab";
        }
        else if (const auto* Panel=Cast<AGreylineConsole>(Focus))
        {
            if (Panel->CanUse(this)) Hint=Panel->bResidence ? "Dwelling" : "Annex";
        }
        else if (Focus && Focus->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
            Hint="Use";
        if (Hint!=AimHint)
        {
            AimHint=Hint;
            Terminal->Refresh();
        }
    }
    if (bBuildMode)
    {
        UpdateBuildPreview();
    }
    else
    {
        bBuildPreviewValid = false;
    }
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
    if (bFirstPerson) return;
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
    if (Terminal) { Terminal->DeactivateWidget(); Terminal->RemoveFromParent(); Terminal = nullptr; }
    RestoreFarmView();
    ClearSelection();
    Super::EndPlay(EndPlayReason);
}

void AFarmPlayerController::FarmHints()
{
    if (AFarmEventHUD* Hints = Cast<AFarmEventHUD>(GetHUD()))
    {
        if (Hints->AreHintsOpen()) Hints->CloseHints();
        else Hints->OpenHints();
    }
}
