#include "FarmPlayerController.h"
#include "CombatSubsystem.h"
#include "CharacterAppearanceComponent.h"
#include "ExpeditionCache.h"
#include "ExpeditionLoadout.h"
#include "FarmTerminal.h"
#include "AshFarmInventorySubsystem.h"
#include "AshFarmWarehouse.h"
#include "Engine/GameInstance.h"
#include "FarmDisaster.h"

void AFarmPlayerController::FarmCharacter(FName Look)
{
#if !UE_BUILD_SHIPPING
    auto* Appearance=GetPawn()?GetPawn()->FindComponentByClass<UCharacterAppearanceComponent>():nullptr;
    if (!Appearance) return;
    if (Look.ToString().Equals(TEXT("SWAT"),ESearchCase::IgnoreCase))
        Appearance->SetLook(EGreylineCharacterLook::SWAT);
    else if (Look.ToString().Equals(TEXT("Astronaut"),ESearchCase::IgnoreCase))
        Appearance->SetLook(EGreylineCharacterLook::Astronaut);
#endif
}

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

UExpeditionLoadoutComponent* AFarmPlayerController::EnsureLoadout(APawn* InPawn) const
{
    if (!IsValid(InPawn)) return nullptr;
    if (!InPawn->FindComponentByClass<UCharacterAppearanceComponent>())
    {
        auto* Appearance=NewObject<UCharacterAppearanceComponent>(InPawn,TEXT("CharacterAppearance"));
        if (Appearance) Appearance->RegisterComponent();
    }
    if (auto* Existing=InPawn->FindComponentByClass<UExpeditionLoadoutComponent>()) return Existing;
    auto* Loadout=NewObject<UExpeditionLoadoutComponent>(InPawn,TEXT("ExpeditionLoadout"));
    if (Loadout) Loadout->RegisterComponent();
    return Loadout;
}

void AFarmPlayerController::BeginPlay()
{
    Super::BeginPlay();
    EnsureLoadout(GetPawn());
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

void AFarmPlayerController::OnPossess(APawn* InPawn)
{
    Super::OnPossess(InPawn);
    EnsureLoadout(InPawn);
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
#include "ExpeditionCache.h"
#include "ExpeditionLoadout.h"
#include "AshFarmInventorySubsystem.h"
#include "AshFarmWarehouse.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"
#include "EngineUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "BasinPopulation.h"
#include "BasinAnimal.h"
#include "CombatTypes.h"
#include "CharacterAppearanceComponent.h"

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
    if (!bFirstPerson && Exploring())
    {
        FRotator Look;
        GetPlayerViewPoint(Origin,Look);
        Direction=Look.Vector();
    }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(FarmInteraction), true);
    Query.AddIgnoredActor(GetPawn());
    const double Reach = (bFirstPerson || Exploring()) && !bBuildMode ? 650.0 : 50000.0;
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
    const auto* Loadout=GetExpeditionLoadout();
    if (Exploring() && (!Terminal || Terminal->GetPage().IsNone()) && !bBuildMode && Loadout && Loadout->HasRifle())
    {
        FireExpeditionRifle();
        return;
    }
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

UExpeditionLoadoutComponent* AFarmPlayerController::GetExpeditionLoadout() const
{
    const APawn* ControlledPawn=GetPawn();
    return ControlledPawn ? ControlledPawn->FindComponentByClass<UExpeditionLoadoutComponent>() : nullptr;
}

void AFarmPlayerController::CombatProbe()
{
#if !UE_BUILD_SHIPPING
    TArray<FString> Lines;
    auto Add=[&](const TCHAR* Key,bool Value){ Lines.Add(FString::Printf(TEXT("%s=%s"),Key,Value?TEXT("true"):TEXT("false"))); };
    auto* Kit=GetExpeditionLoadout();
    Add(TEXT("pawn_loadout"),Kit!=nullptr);
    TArray<AActor*> Caches;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(),AExpeditionCache::StaticClass(),Caches);
    Add(TEXT("cache_count"),Caches.Num()>=2);
    AExpeditionCache* City=nullptr;
    for(AActor* Actor:Caches) if(Actor->GetActorLabel().Contains(TEXT("CityWestSupply"))) City=Cast<AExpeditionCache>(Actor);
    Add(TEXT("city_cache"),City!=nullptr);
    if (City && Kit) City->OnFarmInteracted(this);
    Add(TEXT("rifle_loot"),Kit && Kit->HasRifle());
    Add(TEXT("ammo_loot"),Kit && Kit->GetAmmo()>=30);
    ABasinPopulation* Population=nullptr;
    for(TActorIterator<ABasinPopulation> It(GetWorld());It;++It){Population=*It;break;}
    const bool bMawReady=Population && Population->EnsureCombatProbeMaw();
    Add(TEXT("maw_ready"),bMawReady);
    ABasinAnimal* Maw=nullptr;
    for(TActorIterator<ABasinAnimal> It(GetWorld());It;++It)
        if(It->GetSpecies()==TEXT("Maw") && It->IsLeader()){Maw=*It;break;}
    Add(TEXT("maw_leader"),Maw!=nullptr);
    if(Maw) for(int32 I=0;I<15;++I) Maw->ApplyCombatHit(35.f,this);
    Add(TEXT("maw_defeated"),Maw==nullptr || Maw->IsDefeated() || Maw->IsActorBeingDestroyed());
    TArray<AActor*> TrophyCaches;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(),AExpeditionCache::StaticClass(),TrophyCaches);
    AExpeditionCache* Trophy=nullptr;
    for(AActor* Actor:TrophyCaches) if(Actor->GetActorLabel().StartsWith(TEXT("Maw_Trophy_"))) Trophy=Cast<AExpeditionCache>(Actor);
    Add(TEXT("one_trophy_cache"),Trophy!=nullptr);
    if(Trophy && Kit) Trophy->OnFarmInteracted(this);
    Add(TEXT("trophy_loot"),Kit && Kit->GetCarryQuantity(TEXT("Maw_Trophy"))==1);
    AAshFarmWarehouse* Warehouse=nullptr;
    for(TActorIterator<AAshFarmWarehouse> It(GetWorld());It;++It){Warehouse=*It;break;}
    if(Warehouse) Warehouse->OnFarmInteracted(this);
    auto* Inventory=GetGameInstance()?GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>():nullptr;
    Add(TEXT("trophy_deposit"),Inventory && Inventory->GetQuantity(TEXT("Maw_Trophy"))==1);
    const FString Path=FPaths::ProjectSavedDir()/TEXT("Combat/runtime-probe.json");
    FFileHelper::SaveStringToFile(TEXT("{\n")+FString::Join(Lines,TEXT(",\n"))+TEXT("\n}\n"),*Path);
    UE_LOG(LogTemp,Display,TEXT("COMBAT_PROBE %s"),*Path);
#endif
}

bool AFarmPlayerController::FireExpeditionRifle()
{
    auto* Loadout=GetExpeditionLoadout();
    if (!Exploring() || (Terminal && Terminal->Modal()) || !Loadout || !Loadout->HasRifle()) return false;
    const bool bFired=Loadout->Fire();
    if (!bFired && Terminal) Terminal->Notify(TEXT("未装备步枪或弹药耗尽"));
    else if (bFired && Loadout->GetAmmo()==0 && Terminal) Terminal->Notify(TEXT("弹药耗尽"));
    return bFired;
}

bool AFarmPlayerController::DepositExpeditionPack(FName ResourceId)
{
    auto* Loadout=GetExpeditionLoadout();
    if (!Loadout || !GetGameInstance()) return false;
    auto* Inventory=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
    if (!Inventory) return false;
    const int32 Held=Loadout->GetCarryQuantity(ResourceId);
    const int32 Accepted=Loadout->Deposit(Inventory,ResourceId);
    if (Terminal) Terminal->Notify(Accepted>0 ? FString::Printf(TEXT("存入 %s ×%d，背包剩余 %d"),*ResourceId.ToString(),Accepted,Held-Accepted) : TEXT("仓库已满或没有可存物资"));
    return Accepted>0;
}

void AFarmPlayerController::HandleExpeditionInteract()
{
    if (!Exploring() || (Terminal && Terminal->Modal()) || bBuildMode) return;
    FHitResult Hit;
    if (!TraceFarmActor(Hit) || !Hit.GetActor() || !Hit.GetActor()->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass())) return;
    SelectFarmActor(Hit.GetActor());
    InteractWithSelected();
}

void AFarmPlayerController::HandleContext()
{
    if (Exploring() && (!Terminal || Terminal->GetPage().IsNone()) && !bBuildMode)
    {
        FHitResult FocusHit;
        if (TraceFarmActor(FocusHit) && FocusHit.GetActor() &&
            FocusHit.GetActor()->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
        {
            SelectFarmActor(FocusHit.GetActor());
            InteractWithSelected();
            return;
        }
        FVector Origin,Direction;
        if (DeprojectMousePositionToWorld(Origin,Direction))
        {
            FCollisionQueryParams Query(SCENE_QUERY_STAT(ExpeditionMove),true);
            Query.AddIgnoredActor(GetPawn());
            FHitResult Floor;
            if (GetWorld()->LineTraceSingleByChannel(Floor,Origin,Origin+Direction*50000.f,ECC_Visibility,Query))
                SetFarmDestination(Floor.ImpactPoint);
        }
        return;
    }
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
    if (Exploring() && (!Terminal || Terminal->GetPage().IsNone()) && !bBuildMode)
    {
        HandleExpeditionInteract();
        return;
    }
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
                : FMath::Clamp(Boom->TargetArmLength + Delta, 400.0f, 2000.0f);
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
        if (const auto* Panel=Cast<AGreylineConsole>(Focus))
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
