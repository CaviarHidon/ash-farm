#include "FarmPlayerController.h"
#include "FarmGlazing.h"
#include "CitySiege.h"
#include "NightWatch.h"
#include "CombatSubsystem.h"
#include "CharacterAppearanceComponent.h"
#include "ExpeditionCache.h"
#include "ExpeditionLoadout.h"
#include "SeedLab.h"
#include "FarmTerminal.h"
#include "EclipseBasin.h"
#include "AshFarmInventorySubsystem.h"
#include "AshFarmWarehouse.h"
#include "Engine/GameInstance.h"
#include "FarmDisaster.h"
#include "GreylineRover.h"
#include "GameFramework/Character.h"
#include "Kismet/GameplayStatics.h"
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
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "EngineUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "BasinPopulation.h"
#include "BasinAnimal.h"
#include "CombatTypes.h"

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

void AFarmPlayerController::FarmMask()
{
    if (!GetPawn() || IsDriving() || IsIncapacitated() || bKitMenu || (Terminal && Terminal->Modal())) return;
    if (auto* Appearance=GetPawn()->FindComponentByClass<UCharacterAppearanceComponent>())
        Appearance->ToggleMask();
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
    if (IsVaulting()) return;
    if (IsIncapacitated()) return;
    CloseKit();
    StopFire();
    StopAim();
    if (Terminal && !bBuildMode && !IsDriving() && !bJetpackActive) Terminal->Command("Stock");
}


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
    Input->BindAction(AddAction(TEXT("FarmSentry"),EKeys::T),ETriggerEvent::Started,this,&AFarmPlayerController::CycleSentry);
    Input->BindAction(ContextAction, ETriggerEvent::Started, this, &AFarmPlayerController::HandleContext);
    for (auto Event : {ETriggerEvent::Completed, ETriggerEvent::Canceled})
    {
        Input->BindAction(SelectAction, Event, this, &AFarmPlayerController::StopFire);
        Input->BindAction(ContextAction, Event, this, &AFarmPlayerController::StopAim);
    }
    Input->BindAction(AddAction(TEXT("FarmReload"), EKeys::R), ETriggerEvent::Started, this, &AFarmPlayerController::ReloadWeapon);
    Input->BindAction(AddAction(TEXT("FarmHeal"), EKeys::M), ETriggerEvent::Started, this, &AFarmPlayerController::HealPlayer);
    Input->BindAction(AddAction(TEXT("FarmKit"), EKeys::MiddleMouseButton), ETriggerEvent::Started, this, &AFarmPlayerController::ToggleKit);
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
    Input->BindAction(AddAction(TEXT("FarmStrikeWindow"), EKeys::H), ETriggerEvent::Started, this, &AFarmPlayerController::HandleStrikeWindow);
    Input->BindAction(AddAction(TEXT("FarmMaskToggle"), EKeys::K), ETriggerEvent::Started, this, &AFarmPlayerController::FarmMask);
    Input->BindAction(AddAction(TEXT("FarmInventory"), EKeys::I), ETriggerEvent::Started, this, &AFarmPlayerController::OpenInventory);
    Input->BindAction(AddAction(TEXT("FarmRover"), EKeys::G), ETriggerEvent::Started, this, &AFarmPlayerController::ToggleRover);
    auto* Space = AddAction(TEXT("FarmBrake"), EKeys::SpaceBar);
    Input->BindAction(Space, ETriggerEvent::Started, this, &AFarmPlayerController::HandleJump);
    Input->BindAction(Space, ETriggerEvent::Triggered, this, &AFarmPlayerController::HandleSpace);
    Input->BindAction(Space, ETriggerEvent::Completed, this, &AFarmPlayerController::StopJump);
    Input->BindAction(Space, ETriggerEvent::Canceled, this, &AFarmPlayerController::StopJump);
    Input->BindAction(AddAction(TEXT("FarmSprint"), EKeys::LeftShift), ETriggerEvent::Triggered, this, &AFarmPlayerController::HandleSprint);
    Input->BindAction(AddAction(TEXT("FarmJetpack"), EKeys::J), ETriggerEvent::Started, this, &AFarmPlayerController::ToggleJetpack);
    Input->BindAction(AddAction(TEXT("FarmDescend"), EKeys::LeftControl), ETriggerEvent::Triggered, this, &AFarmPlayerController::HandleDescend);
    int32 Number = 1;
    for (const FKey& Key : {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five})
    {
        auto* GearAction = AddAction(*FString::Printf(TEXT("FarmGear%d"),Number), Key);
        Input->BindAction(GearAction, ETriggerEvent::Started, this, &AFarmPlayerController::SelectGear, Number);
        ++Number;
    }
    Subsystem->AddMappingContext(FarmMapping, 0);
}

bool AFarmPlayerController::AimAtWindow(bool bPreview) const
{
    if (!bFirstPerson || bBuildMode || IsDriving() || bKitMenu || IsVaulting() || IsIncapacitated() ||
        GetViewTarget()!=GetPawn() ||
        (Terminal && !Terminal->GetPage().IsNone())) return false;
    FVector Eye;
    FRotator Aim;
    GetPlayerViewPoint(Eye,Aim);
    auto* Windows=GetWorld()->GetSubsystem<UFarmWindowSystem>();
    return Windows && Windows->Strike(Eye,Eye+Aim.Vector()*4500.,GetPawn(),bPreview);
}

bool AFarmPlayerController::StrikeWindow()
{
    return AimAtWindow(false);
}

void AFarmPlayerController::HandleStrikeWindow()
{
    StrikeWindow();
}

bool AFarmPlayerController::TraceFarmActor(FHitResult& Hit) const
{
    FVector Origin;
    FVector Direction;
    if (!GetWorld() || IsDriving() || bJetpackActive) return false;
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
    // Keep the eye-level interaction limit. Shoulder traces start behind the pawn.
    const double Reach = Exploring() && !bBuildMode ? (bFirstPerson ? 450.0 : 650.0) : 50000.0;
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
    if (IsDriving() || bJetpackActive) return false;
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
    if (IsDriving() || bJetpackActive) return false;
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
    if (IsVaulting()) return;
    if (IsDriving() || bJetpackActive) return;
    if (IsIncapacitated() || (Terminal && Terminal->Modal())) return;
    if (bKitMenu)
    {
        const int32 Slot=HoveredKitSlot();
        CloseKit();
        ChooseSlot(Slot);
        return;
    }
    if (HasFieldControl())
    {
        if (UseFieldTarget(false)) return;
        auto* Kit=GetExpeditionLoadout();
        if (!Kit || HealTime>0.f || ReachTime>0.f) return;
        bTriggerHeld=Kit->GetWeapon()==EFieldWeapon::Rifle || Kit->GetWeapon()==EFieldWeapon::Laser;
        Kit->Fire();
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
        if (MountGhost)
        {
            UpdateBuildPreview();
            auto* Watch=ANightWatch::Find(GetWorld());
            if (bBuildPreviewValid && Watch && Watch->Deploy(BuildPreviewLocation,MountGhost->IsLaser()))
            {
                CancelBuildMode();
                if (Terminal) Terminal->Notify(TEXT("Sentry online    /    Unlimited ammunition"));
            }
            return;
        }
        if (bBuildPreviewValid && TraceFarmActor(Hit) && Hit.GetActor()
            && Hit.GetActor()->ActorHasTag(TEXT("FarmGround")))
        {
            if (bDelegateBuild && Terminal)
            {
                auto* D=GetWorld()->GetSubsystem<UFarmDispatch>();
                Terminal->Notify(D && D->Submit(BuildRecipeId,nullptr,Hit.Location)?TEXT("Construction order placed"):TEXT("Site unavailable"));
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
    auto Add=[&](const TCHAR* Key,bool Value){ Lines.Add(FString::Printf(TEXT("  \"%s\": %s"),Key,Value?TEXT("true"):TEXT("false"))); };
    auto* Kit=GetExpeditionLoadout();
    Add(TEXT("pawn_loadout"),Kit!=nullptr);
    const bool bReturnToMap=!Exploring();
    if (bReturnToMap) FarmExplore();
    TArray<AActor*> Caches;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(),AExpeditionCache::StaticClass(),Caches);
    Add(TEXT("cache_count"),Caches.Num()>=3);
    AExpeditionCache* City=nullptr;
    AExpeditionCache* Armory=nullptr;
    for (AActor* Actor:Caches)
    {
        auto* Cache=CastChecked<AExpeditionCache>(Actor);
        if (Cache->CacheId=="CityWestSupply") City=Cache;
        if (Cache->CacheId=="FarmArmory") Armory=Cache;
    }
    Add(TEXT("city_cache"),City!=nullptr);
    if (City && Kit) IFarmInteractable::Execute_OnFarmInteracted(City,this);
    Add(TEXT("rifle_loot"),Kit && Kit->HasRifle());
    Add(TEXT("ammo_loot"),Kit && Kit->GetAmmo()>=30);
    if (Armory && Kit) IFarmInteractable::Execute_OnFarmInteracted(Armory,this);
    Add(TEXT("armory_ready"),Armory && Armory->RestockRemaining()>0.f && Kit &&
        Kit->Owns(EFieldWeapon::Launcher) && Kit->Owns(EFieldWeapon::Laser));
    ABasinPopulation* Population=nullptr;
    for(TActorIterator<ABasinPopulation> It(GetWorld());It;++It){Population=*It;break;}
    const bool bMawReady=Population && Population->EnsureCombatProbeMaw();
    Add(TEXT("maw_ready"),bMawReady);
    ABasinAnimal* Maw=nullptr;
    for(TActorIterator<ABasinAnimal> It(GetWorld());It;++It)
        if(It->GetSpecies()==TEXT("Maw") && It->IsLeader()){Maw=*It;break;}
    Add(TEXT("maw_leader"),Maw!=nullptr);
    const FName TrophyId=Maw ? FName(*FString::Printf(TEXT("MawTrophy_%d"),Maw->GetClanId())) : NAME_None;
    for(int32 I=0;I<15 && IsValid(Maw) && !Maw->IsDefeated();++I) Maw->ApplyCombatHit(35.f,GetPawn());
    Add(TEXT("maw_defeated"),Maw && (!IsValid(Maw) || Maw->IsDefeated() || Maw->IsActorBeingDestroyed()));
    TArray<AActor*> TrophyCaches;
    UGameplayStatics::GetAllActorsOfClass(GetWorld(),AExpeditionCache::StaticClass(),TrophyCaches);
    AExpeditionCache* Trophy=nullptr;
    int32 Matching=0;
    for(AActor* Actor:TrophyCaches)
    {
        auto* Cache=CastChecked<AExpeditionCache>(Actor);
        if(!TrophyId.IsNone() && Cache->CacheId==TrophyId) { Trophy=Cache; ++Matching; }
    }
    Add(TEXT("one_trophy_cache"),Matching==1);
    if(Trophy && Kit) IFarmInteractable::Execute_OnFarmInteracted(Trophy,this);
    Add(TEXT("trophy_loot"),Kit && Kit->GetCarryQuantity(TEXT("Maw_Trophy"))==1);
    AAshFarmWarehouse* Warehouse=nullptr;
    for(TActorIterator<AAshFarmWarehouse> It(GetWorld());It;++It){Warehouse=*It;break;}
    auto* Inventory=GetGameInstance()?GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>():nullptr;
    const int32 Previous=Inventory ? Inventory->GetQuantity(TEXT("Maw_Trophy")) : 0;
    if(Warehouse) IFarmInteractable::Execute_OnFarmInteracted(Warehouse,this);
    Add(TEXT("trophy_deposit"),Inventory && Inventory->GetQuantity(TEXT("Maw_Trophy"))==Previous+1);
    if (bReturnToMap && Exploring()) FarmExplore();
    const FString Path=FPaths::ProjectSavedDir()/TEXT("Combat/runtime-probe.json");
    if (!IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true) ||
        !FFileHelper::SaveStringToFile(TEXT("{\n")+FString::Join(Lines,TEXT(",\n"))+TEXT("\n}\n"),*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
    {
        UE_LOG(LogTemp,Error,TEXT("Could not save combat probe to %s"),*Path);
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("COMBAT_PROBE %s"),*Path);
#endif
}

bool AFarmPlayerController::FireExpeditionRifle()
{
    auto* Loadout=GetExpeditionLoadout();
    return HasFieldControl() && Loadout && Loadout->GetWeapon()==EFieldWeapon::Rifle && Loadout->Fire();
}

bool AFarmPlayerController::DepositExpeditionPack(FName ResourceId)
{
    auto* Loadout=GetExpeditionLoadout();
    if (!Loadout || !GetGameInstance()) return false;
    auto* Inventory=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
    if (!Inventory) return false;
    const int32 Held=Loadout->GetCarryQuantity(ResourceId);
    const int32 Accepted=Loadout->Deposit(Inventory,ResourceId);
    if (Terminal) Terminal->Notify(Accepted>0 ? FString::Printf(TEXT("Stored %s x%d   /   %d in pack"),*Inventory->ResourceLabel(ResourceId),Accepted,Held-Accepted) : TEXT("Pack empty or storage full"));
    return Accepted>0;
}

bool AFarmPlayerController::UseFieldTarget(bool bSecondary)
{
    FHitResult Hit;
    AActor* Target=TraceFarmActor(Hit) ? Hit.GetActor() : nullptr;
    if (IsValid(Target) && Target->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
    {
        StartReach();
        // Loot has no inspection page. Selecting a crate would open the stock ledger.
        if (Target->IsA<AExpeditionCache>() || Target->IsA<ACityRelay>() || Target->IsA<AWatchGun>())
            IFarmInteractable::Execute_OnFarmInteracted(Target,this);
        else if (SelectFarmActor(Target) && (bSecondary || Target->IsA<AAshFarmWarehouse>()))
            InteractWithSelected();
        return true;
    }
    if (IsValid(Basin) && Basin->CanUsePointer(this,bSecondary) && Basin->Interact(this))
    {
        StartReach();
        return true;
    }
    if (bSecondary && bFirstPerson && CanEnterRover())
    {
        ToggleRover();
        return true;
    }
    if (bSecondary && bFirstPerson && TryVault()) return true;
    return false;
}

void AFarmPlayerController::HandleContext()
{
    if (IsVaulting()) return;
    if (bKitMenu) { CloseKit(); return; }
    if (IsIncapacitated() || bJetpackActive || (Terminal && Terminal->Modal())) return;
    if (IsDriving()) { ToggleRover(); return; }
    if (bBuildMode) { CancelBuildMode(); return; }
    if (HasFieldControl())
    {
        if (UseFieldTarget(true)) return;
        if (bFirstPerson)
        {
            bAimHeld=true;
            return;
        }
        FVector Origin,Direction;
        if (DeprojectMousePositionToWorld(Origin,Direction))
        {
            FCollisionQueryParams Query(SCENE_QUERY_STAT(ExpeditionMove),true,GetPawn());
            FHitResult Floor;
            if (GetWorld()->LineTraceSingleByChannel(Floor,Origin,Origin+Direction*50000.f,ECC_Visibility,Query))
                SetFarmDestination(Floor.ImpactPoint);
        }
        return;
    }
    if (bFirstPerson) { HandleInteract(); return; }
    FHitResult Hit;
    if (!TraceFarmActor(Hit)) return;
    if (AActor* Actor = Hit.GetActor(); IsValid(Actor)
        && Actor->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
    {
        SelectFarmActor(Actor);
        InteractWithSelected();
    }
    else SetFarmDestination(Hit.Location);
}

bool AFarmPlayerController::SetFarmDestination(FVector Destination)
{
    if (IsDriving() || bJetpackActive || IsVaulting() || IsIncapacitated() || !IsValid(GetPawn()) || Destination.ContainsNaN())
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
    if (IsVaulting()) return;
    if (IsDriving() || bJetpackActive || bKitMenu || bBuildMode || IsIncapacitated() || (Terminal && Terminal->Modal())) return;
    if (HasFieldControl())
    {
        if (IsValid(Basin) && Basin->Interact(this)) { StartReach(); return; }
        UseFieldTarget(true);
    }
    else InteractWithSelected();
}

AFarmBuilding* AFarmPlayerController::BuildAt(FVector Location, FName RecipeId)
{
    if (IsDriving() || bJetpackActive) return nullptr;
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    return Buildings ? Buildings->Build(RecipeId, Location) : nullptr;
}

bool AFarmPlayerController::UpgradeSelectedBed()
{
    if (IsDriving() || bJetpackActive) return false;
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    APlantBed* Bed = Cast<APlantBed>(GetSelectedFarmActor());
    return Buildings && Bed && Buildings->InstallGreenhouse(Bed);
}

void AFarmPlayerController::CycleSentry()
{
    BeginSentry(MountGhost && !MountGhost->IsLaser());
}

void AFarmPlayerController::BeginSentry(bool Laser)
{
    if (IsDriving() || IsIncapacitated() || bKitMenu || bJetpackActive || IsVaulting() ||
        (Terminal && Terminal->Modal()) || !ANightWatch::Find(GetWorld())) return;
    if (bBuildMode) CancelBuildMode();
    ClearSelection();
    StopFire();
    StopAim();
    MountGhost=GetWorld()->SpawnActor<AWatchGun>(FVector(0,0,-2000),FRotator::ZeroRotator);
    if (!MountGhost) return;
    MountGhost->Assemble(Laser,true);
    bBuildMode=true;
    bDelegateBuild=false;
    BuildRecipeId=Laser?"WatchBeam":"WatchMG";
    UpdateBuildPreview();
}

void AFarmPlayerController::HandleBuild()
{
    if (IsVaulting()) return;
    if (IsIncapacitated() || bKitMenu) return;
    if (IsDriving() || bJetpackActive) return;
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
    if (bKitMenu) { CloseKit(); return; }
    if (bBuildMode) CancelBuildMode();
    else if (Terminal) Terminal->Command("Close");
}

void AFarmPlayerController::CancelBuildMode()
{
    if (MountGhost)
    {
        MountGhost->Destroy();
        MountGhost=nullptr;
    }
    MountHint.Reset();
    bBuildMode = false;
    bDelegateBuild=false;
    bBuildPreviewValid = false;
    PreviewExtent=FVector::ZeroVector;
}

bool AFarmPlayerController::ShelterFootprint(FVector& Base,FVector& Radius,bool& Available) const
{
    if (!bBuildMode || MountGhost || PreviewExtent.IsNearlyZero()) return false;
    Base=BuildPreviewLocation;
    Radius=PreviewExtent;
    Available=bBuildPreviewValid;
    return true;
}

void AFarmPlayerController::UpdateBuildPreview()
{
    FHitResult Hit;
    UFarmBuildingSubsystem* Buildings = GetWorld() ? GetWorld()->GetSubsystem<UFarmBuildingSubsystem>() : nullptr;
    bBuildPreviewValid = false;
    if (MountGhost)
    {
        const auto* Watch=ANightWatch::Find(GetWorld());
        const bool Laser=MountGhost->IsLaser();
        const bool Ground=Watch && TraceFarmActor(Hit) && Hit.ImpactNormal.Z>.93 && FMath::Abs(Hit.ImpactPoint.Z)<30 &&
            (!Exploring() || (GetPawn() && FVector::DistSquared(GetPawn()->GetActorLocation(),Hit.ImpactPoint)<1300.*1300.));
        const FString Problem=Ground ? Watch->SiteError(Hit.ImpactPoint,Laser) : TEXT("Aim at level ground nearby");
        MountGhost->SetActorHiddenInGame(!Ground);
        bBuildPreviewValid=Problem.IsEmpty();
        if (Ground)
        {
            BuildPreviewLocation=Hit.ImpactPoint;
            MountGhost->SetActorLocationAndRotation(BuildPreviewLocation,FRotator(0,Watch->GetGate().X<0?180:0,0));
            MountGhost->SetIndicator(bBuildPreviewValid);
        }
        MountHint=FString::Printf(TEXT("%s   /   %d timber     T  Switch     RMB  Cancel     %s"),
            Laser?TEXT("Laser"):TEXT("Auto MG"),AWatchGun::Cost(Laser),bBuildPreviewValid?TEXT("LMB  Place"):*Problem);
        return;
    }
    MountHint=TEXT("Shelter     Aim at open ground     RMB Cancel");
    PreviewExtent=FVector::ZeroVector;
    if (!Buildings || !TraceFarmActor(Hit) || !Hit.GetActor() || !Hit.GetActor()->ActorHasTag(TEXT("FarmGround"))) return;
    const FVector Extent = Buildings->GetPreviewExtent(BuildRecipeId);
    if (Extent.IsNearlyZero()) return;
    BuildPreviewLocation = Hit.Location;
    bBuildPreviewValid = Buildings->CanBuild(BuildRecipeId, BuildPreviewLocation);
    PreviewExtent=Extent;
    MountHint=bBuildPreviewValid?TEXT("Shelter     LMB Place     RMB Cancel"):
        TEXT("Shelter     Check the site and timber     RMB Cancel");
}

void AFarmPlayerController::HandleUpgrade()
{
    if (IsVaulting()) return;
    if (IsIncapacitated() || bKitMenu) return;
    UpgradeSelectedBed();
}

void AFarmPlayerController::Pan(const FVector& Direction)
{
    if (IsVaulting()) return;
    if (IsIncapacitated() || bKitMenu) return;
    if (IsDriving())
    {
        DriveInput += FVector2D(Direction.X, Direction.Y);
        return;
    }
    if (bFirstPerson && Terminal && !Terminal->GetPage().IsNone()) return;
    bMovingToDestination = false;
    if (APawn* ControlledPawn = GetPawn())
    {
        const USpringArmComponent* Boom = ExploreArm.Get();
        const FVector Travel = Boom
            ? FRotator(0., Boom->GetComponentRotation().Yaw, 0.).RotateVector(Direction)
            : Direction;
        if (bJetpackActive) FlightInput += Travel;
        else ControlledPawn->AddMovementInput(Travel, 1.0f);
    }
}

void AFarmPlayerController::PanForward() { Pan(FVector::ForwardVector); }
void AFarmPlayerController::PanBackward() { Pan(-FVector::ForwardVector); }
void AFarmPlayerController::PanLeft() { Pan(-FVector::RightVector); }
void AFarmPlayerController::PanRight() { Pan(FVector::RightVector); }

void AFarmPlayerController::Zoom(float Delta)
{
    if (IsVaulting()) return;
    if (IsIncapacitated() || bKitMenu) return;
    if (bJetpackActive)
    {
        SelectGear(Gear + (Delta < 0.f ? 1 : -1));
        return;
    }
    if (IsDriving())
    {
        Rover->ChangeDistance(Delta);
        return;
    }
    if (bFirstPerson)
    {
        if (auto* Kit=GetExpeditionLoadout(); Kit && HasFieldControl() && HealTime<=0.f)
        {
            StopFire();
            StopAim();
            Kit->Cycle(Delta<0 ? 1 : -1);
        }
        return;
    }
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

void AFarmPlayerController::RegisterRover(AGreylineRover* Vehicle)
{
    Rover = Vehicle;
}

AGreylineRover* AFarmPlayerController::GetRover() const
{
    if (!IsDriving())
        if (auto* Vehicle=AGreylineRover::Nearby(Cast<ACharacter>(GetPawn()))) return Vehicle;
    return Rover.Get();
}

bool AFarmPlayerController::IsDriving() const
{
    return Rover.IsValid() && Rover->Occupied();
}

bool AFarmPlayerController::IsFirstPerson() const
{
    return IsDriving() ? Rover->InCabin() : bFirstPerson;
}

float AFarmPlayerController::GetRoverSpeedKmh() const
{
    return Rover.IsValid() ? Rover->SpeedKmh() : 0.f;
}

bool AFarmPlayerController::CanEnterRover() const
{
    return Rover.IsValid() && !IsDriving() && !bJetpackActive && !bBuildMode && !IsVaulting() && (!Terminal || !Terminal->Modal())
        && AGreylineRover::Nearby(Cast<ACharacter>(GetPawn()))!=nullptr;
}

void AFarmPlayerController::ToggleRover()
{
    if (IsVaulting()) return;
    if (IsIncapacitated() || bKitMenu) return;
    if (!Rover.IsValid() || bJetpackActive || bBuildMode || (Terminal && Terminal->Modal())) return;
    if (IsDriving())
    {
        if (!Rover->Dismount())
        {
            if (Terminal) Terminal->Notify(Rover->Aircraft() ? TEXT("Shift to brake. Hold Ctrl to land on clear ground.")
                : FMath::Abs(GetRoverSpeedKmh())>.972f ? TEXT("Hold Space to stop before exiting") : TEXT("No room to exit. Move the vehicle."));
            return;
        }
        SetViewTarget(GetPawn());
        NextAimCheck = 0.;
        if (Terminal) Terminal->Notify(FString::Printf(TEXT("%s parked"),Rover->Callsign()));
    }
    else
    {
        auto* Nearby=AGreylineRover::Nearby(Cast<ACharacter>(GetPawn()));
        if (!Nearby || !Nearby->Board(Cast<ACharacter>(GetPawn()), bFirstPerson))
        {
            if (Terminal) Terminal->Notify(TEXT("Move beside a vehicle and press G"));
            return;
        }
        Rover=Nearby;
        bMovingToDestination = false;
        RemoveJetpack();
        bSprinting = bSprintRequested = false;
        ApplyTravelView();
        AimHint = NAME_None;
        ClearSelection();
        SetViewTarget(Rover.Get());
        if (Terminal) Terminal->Notify(Rover->Armed() ? TEXT("Mouse to aim   /   LMB to fire   /   F for gun sight")
            : TEXT("MMB drag to look   /   Wheel to zoom   /   RMB to exit"));
    }
    DriveInput = FVector2D::ZeroVector;
    bBrakeRequested = false;
    bNearRover = CanEnterRover();
    SyncFirstPersonInput();
    if (Terminal) Terminal->Refresh();
}

void AFarmPlayerController::UpdateRover(float DeltaSeconds)
{
    SyncFirstPersonInput();
    // The season clock supports 2x and 4x. Preserve real-time handling and stopping distance.
    const float Dt = DeltaSeconds / FMath::Max(.01f, UGameplayStatics::GetGlobalTimeDilation(GetWorld()));
    const bool bMenu = Terminal && !Terminal->GetPage().IsNone();
    if (!bMenu)
    {
        if (GetViewTarget()!=Rover.Get()) SetViewTarget(Rover.Get());
        float DX = 0.f, DY = 0.f;
        if (Rover->Armed() || IsInputKeyDown(EKeys::MiddleMouseButton)) GetInputMouseDelta(DX,DY);
        const int32 Yaw = IsInputKeyDown(EKeys::Right) - IsInputKeyDown(EKeys::Left);
        const int32 Pitch = IsInputKeyDown(EKeys::Up) - IsInputKeyDown(EKeys::Down);
        Rover->LookAround(Yaw*105.f*Dt + DX*.6f, Pitch*65.f*Dt + DY*.6f);
    }
    const float Vertical=float(int32(bBrakeRequested || IsInputKeyDown(EKeys::SpaceBar))-int32(IsInputKeyDown(EKeys::LeftControl)));
    Rover->SetFlightAndFire(bMenu?0.f:Vertical,!bMenu && (IsInputKeyDown(EKeys::LeftMouseButton) || WasInputKeyJustPressed(EKeys::LeftMouseButton)));
    Rover->Drive(Dt,bMenu?0.f:float(DriveInput.X),bMenu?0.f:float(DriveInput.Y),
        bMenu || (Rover->Aircraft()?IsInputKeyDown(EKeys::LeftShift):bBrakeRequested));
    DriveInput = FVector2D::ZeroVector;
    bBrakeRequested = false;
}

void AFarmPlayerController::RestoreFarmView()
{
    LeaveFirstPerson();
    EndTravel();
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
    if (IsVaulting()) return;
    if (IsIncapacitated()) return;
    CloseKit();
    StopFire();
    StopAim();
    if (IsDriving())
    {
        Rover->SetCabin(false);
        if (Terminal) Terminal->Refresh();
        return;
    }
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
    BeginTravel();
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

void AFarmPlayerController::FarmBasin()
{
    FarmTide(0);
}

void AFarmPlayerController::FarmTide(int32 Stop)
{
#if !UE_BUILD_SHIPPING
    if (!IsValid(Basin) || !GetPawn() || IsDriving() || bJetpackActive || bBuildMode
        || (Terminal && !Terminal->GetPage().IsNone())) return;
    if (!bFirstPerson) FarmFirstPerson();
    if (USpringArmComponent* Boom = ExploreArm.Get())
    {
        bMovingToDestination = false;
        // Walkable approaches to the sanctuary, checkpoint, observatory and spiral furnace.
        const FVector Stops[]={{12650,1200,640},{14900,-16200,1300},{7500,7200,278},{-8500,-13400,220},
                               {16810,9268,1290},{-11665,-14670,2080}};
        const FRotator Views[]={{19.,-174.6,0.},{11.,4.,0.},{16.,11.,0.},{18.,-165.,0.},
                                {29.,-9.6,0.},{9.,168.5,0.}};
        FVector At;
        FRotator Facing;
        if (Stop==12)
        {
            // Look south across the plaza to the relocated sanctuary's main portal.
            GetPawn()->SetActorLocation(AEclipseBasin::Origin + FVector(17800,-12600,1290),false,nullptr,ETeleportType::TeleportPhysics);
            Boom->SetWorldRotation(FRotator(14.,180.,0.));
            return;
        }
        if (AEclipseBasin::StationView(Stop-6,At,Facing))
        {
            GetPawn()->SetActorLocation(AEclipseBasin::Origin + At,false,nullptr,ETeleportType::TeleportPhysics);
            Boom->SetWorldRotation(Facing);
            return;
        }
        const int32 I=FMath::Clamp(Stop,0,5);
        GetPawn()->SetActorLocation(AEclipseBasin::Origin + Stops[I],false,nullptr,ETeleportType::TeleportPhysics);
        Boom->SetWorldRotation(Views[I]);
    }
#endif
}

void AFarmPlayerController::FarmFirstPerson()
{
    if (IsVaulting()) return;
    if (IsIncapacitated()) return;
    CloseKit();
    StopFire();
    StopAim();
    if (IsDriving())
    {
        Rover->SetCabin(!Rover->InCabin());
        if (Terminal) Terminal->Refresh();
        return;
    }
    if (bFirstPerson)
    {
        if (bReturnToShoulder || bJetpackActive) FarmExplore();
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
        if (Mesh->FirstPersonPrimitiveType != EFirstPersonPrimitiveType::None || Mesh->ComponentHasTag(TEXT("ExpeditionFX"))) continue;
        Mesh->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::WorldSpaceRepresentation);
        WorldMeshes.Add(Mesh);
    }
    EnterFieldView();
    ApplyTravelView();
    SyncFirstPersonInput();
    if (Terminal) Terminal->Refresh();
}

void AFarmPlayerController::LeaveFirstPerson()
{
    if (!bFirstPerson) return;
    ExitFieldView();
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
    ApplyTravelView();
    SyncFirstPersonInput();
}

void AFarmPlayerController::SyncFirstPersonInput()
{
    // Inspect is non-modal but its plant and pump controls still need a pointer.
    const bool bCapture = !bKitMenu && (bFirstPerson || IsDriving()) && (!Terminal || Terminal->GetPage().IsNone());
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
    const double MouseScale = bFirstPerson ? .8 - .38*AimAlpha : .23;
    Look.Yaw += 105. * Yaw * DeltaSeconds + DX * MouseScale;
    Look.Pitch = FMath::Clamp(Look.Pitch + 65. * Pitch * DeltaSeconds + DY * MouseScale,
        bFirstPerson ? -85. : -72., bFirstPerson ? 85. : 57.);
    Boom->SetWorldRotation(Look);
}

void AFarmPlayerController::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (IsVaulting()) UpdateVault(DeltaSeconds);
    TickFieldView(DeltaSeconds);
    if (IsIncapacitated() || bKitMenu) return;
    if (PendingPlaneRestore.IsValid() && !PendingPlaneRestore->IsFalling())
    {
        PendingPlaneRestore->SetPlaneConstraintEnabled(true);
        PendingPlaneRestore.Reset();
    }
    if (IsDriving())
    {
        UpdateRover(DeltaSeconds);
        return;
    }
    if ((bJetpackActive || WalkingMovement.IsValid()) &&
        (!WalkingMovement.IsValid() || !ExploreArm.IsValid() || ExploreArm->GetOwner()!=GetPawn()))
        RestoreFarmView();
    if (WalkingMovement.IsValid()) UpdateTravel(DeltaSeconds);
    if (Terminal && Rover.IsValid() && GetWorld()->GetRealTimeSeconds()>=NextRoverCheck)
    {
        NextRoverCheck = GetWorld()->GetRealTimeSeconds() + .15;
        const bool bCanBoard = CanEnterRover();
        if (bNearRover!=bCanBoard)
        {
            bNearRover = bCanBoard;
            Terminal->Refresh();
        }
    }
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
        if (AimAtWindow(true))
            Hint="BreakWindow";
        else if (const auto* Crate=Cast<AExpeditionCache>(Focus))
            Hint=Crate->bCollected?"Empty":Crate->RestockRemaining()>0.f?"Restock":Crate->CacheId=="FarmArmory"?"Armory":"Supply";
        else if (Cast<ACityRelay>(Focus)) Hint="CityRelay";
        else if (Cast<AWatchGun>(Focus)) Hint="Sentry";
        else if (Cast<AAshFarmWarehouse>(Focus)) Hint="Store";
        else if (const auto* Lab=Cast<ASeedLab>(Focus))
        {
            if (Lab->CanUse(this)) Hint=Lab->SiteIndex>=0?"Sample":Lab->bHatch?"Hatch":"Lab";
        }
        else if (const auto* Panel=Cast<AGreylineConsole>(Focus))
        {
            if (Panel->CanUse(this)) Hint=Panel->bResidence ? "Dwelling" : "Annex";
        }
        else if (Focus && Focus->GetClass()->ImplementsInterface(UFarmInteractable::StaticClass()))
            Hint="Use";
        else if (IsValid(Basin) && Basin->CanUsePointer(this,false)) Hint="Basin";
        else if (!bBuildMode && CanVault()) Hint="Vault";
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
    if (!bFirstPerson && !GetSelectedFarmActor()) SelectedActor.Reset();
}

void AFarmPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (MountGhost) CancelBuildMode();
    if (IsDriving()) Rover->Dismount(true);
    if (Terminal) { Terminal->DeactivateWidget(); Terminal->RemoveFromParent(); Terminal = nullptr; }
    RestoreFarmView();
    if (PendingPlaneRestore.IsValid()) PendingPlaneRestore->SetPlaneConstraintEnabled(true);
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
