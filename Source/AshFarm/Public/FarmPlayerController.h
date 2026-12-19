#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "FarmPlayerController.generated.h"

class UInputAction;
class UInputMappingContext;
class AFarmBuilding;
class AGreylineJetpack;
class AGreylineRover;
class USpringArmComponent;
class UCameraComponent;
class UMeshComponent;
class UCharacterMovementComponent;
class APawn;
class UExpeditionLoadoutComponent;

/** Mouse selection and keyboard camera controls for the farm map. */
UCLASS()
class ASHFARM_API AFarmPlayerController : public APlayerController
{
    GENERATED_BODY()

public:
    AFarmPlayerController();
    virtual void BeginPlay() override;
    virtual void OnPossess(APawn* InPawn) override;
    UPROPERTY(BlueprintReadOnly, Transient, Category="Farm|UI")
    TObjectPtr<class UFarmTerminal> Terminal;
    bool Exploring() const { return ExploreArm.IsValid() || IsDriving(); }
    void BeginPlacement(bool Delegate=false) { if (!bBuildMode) HandleBuild(); bDelegateBuild=bBuildMode && Delegate; }
    bool bDelegateBuild=false;
    void OpenInventory();

    /** Toggle the event readout from the in-game console. */
    UFUNCTION(Exec)
    void FarmHints();

    UFUNCTION(Exec)
    void FarmExplore();

    /** F enters eye-level movement and returns to the preceding farm or shoulder view. */
    UFUNCTION(Exec)
    void FarmFirstPerson();

    UFUNCTION(Exec)
    void FarmBasin();

    UFUNCTION(Exec)
    void FarmTide(int32 Stop=1);

    UPROPERTY(Transient)
    TObjectPtr<class AEclipseBasin> Basin;

    UFUNCTION(BlueprintPure, Category = "Farm|Camera")
    bool IsFirstPerson() const;
    FName InteractionHint() const { return AimHint; }

    void RegisterRover(AGreylineRover* Vehicle);
    UFUNCTION(BlueprintPure, Category = "Farm|Rover")
    AGreylineRover* GetRover() const;
    UFUNCTION(BlueprintPure, Category = "Farm|Rover")
    bool CanEnterRover() const;
    UFUNCTION(BlueprintPure, Category = "Farm|Rover")
    bool IsDriving() const;
    UFUNCTION(BlueprintPure, Category = "Farm|Rover")
    float GetRoverSpeedKmh() const;
    UFUNCTION(BlueprintCallable, Category = "Farm|Rover")
    void ToggleRover();

    UFUNCTION(BlueprintPure, Category = "Farm|Movement")
    bool IsJetpackActive() const { return bJetpackActive; }
    UFUNCTION(BlueprintPure, Category = "Farm|Movement")
    bool IsSprinting() const { return bSprinting; }
    UFUNCTION(BlueprintPure, Category = "Farm|Movement")
    float GetJetpackAltitudeMeters() const { return HeightAboveGround * .01f; }
    UFUNCTION(BlueprintPure, Category = "Farm|Movement")
    int32 GetJetpackGear() const { return Gear; }
    UFUNCTION(BlueprintPure, Category = "Farm|Movement")
    float GetJetpackCruiseMps() const;
    UFUNCTION(BlueprintCallable, Category = "Farm|Movement")
    void ToggleJetpack();

    /** Called at page transitions so paused season dialogs can release the cursor immediately. */
    void SyncFirstPersonInput();

    /** Exercise the same disaster lifecycle as the automatic schedule. */
    UFUNCTION(Exec)
    void FarmDisaster(FName Type, int32 Minutes=120);

    UFUNCTION(BlueprintCallable, Category = "Farm|Interaction")
    bool SelectFarmActor(AActor* Actor);

    UFUNCTION(BlueprintCallable, Category = "Farm|Interaction")
    bool InteractWithSelected();

    UFUNCTION(BlueprintPure, Category = "Farm|Interaction")
    AActor* GetSelectedFarmActor() const;

    UFUNCTION(BlueprintCallable, Category = "Farm|Interaction")
    bool TraceFarmActor(FHitResult& Hit) const;

    UFUNCTION(BlueprintCallable, Category = "Farm|Movement")
    bool SetFarmDestination(FVector Destination);

    UFUNCTION(BlueprintCallable,Category="Expedition|Combat")
    bool FireExpeditionRifle();
    UFUNCTION(BlueprintCallable,Category="Expedition|Combat")
    bool DepositExpeditionPack(FName ResourceId);
    UFUNCTION(Exec)
    void CombatProbe();
    UFUNCTION(Exec)
    void FarmCharacter(FName Look);
    UFUNCTION(BlueprintPure,Category="Expedition|Combat")
    UExpeditionLoadoutComponent* GetExpeditionLoadout() const;

    UFUNCTION(BlueprintCallable, Category = "Farm|Building")
    AFarmBuilding* BuildAt(FVector Location, FName RecipeId);

    UFUNCTION(BlueprintCallable, Category = "Farm|Building")
    bool UpgradeSelectedBed();

    virtual void Tick(float DeltaSeconds) override;

protected:
    virtual void SetupInputComponent() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    UExpeditionLoadoutComponent* EnsureLoadout(APawn* Pawn) const;
    TWeakObjectPtr<AGreylineRover> Rover;
    FVector2D DriveInput = FVector2D::ZeroVector;
    double NextRoverCheck = 0.;
    bool bNearRover = false;
    bool bBrakeRequested = false;
    void HandleSpace();
    void UpdateRover(float DeltaSeconds);

    TWeakObjectPtr<AGreylineJetpack> Jetpack;
    TWeakObjectPtr<UCharacterMovementComponent> PendingPlaneRestore;
    FVector FlightInput = FVector::ZeroVector;
    float HeightAboveGround = 0.f;
    float TakeoffTime = 0.f;
    float SavedFlySpeed = 0.f;
    float SavedAirBrake = 0.f;
    float SavedFlightCameraLagLimit = 0.f;
    bool bSavedConstrainToPlane = false;
    bool bJetpackActive = false;
    bool bSprinting = false;
    bool bSprintRequested = false;
    bool bAscendRequested = false;
    bool bDescendRequested = false;
    int32 Gear = 2;
    bool CanTravel() const;
    void HandleJump();
    void StopJump();
    void HandleSprint();
    void HandleDescend();
    void SelectGear(int32 Number);
    void BeginTravel();
    void EndTravel();
    void ApplyTravelView();
    void UpdateTravel(float DeltaSeconds);
    void Fly(float DeltaSeconds, float Vertical);
    void StopFlight(bool bLanded);
    void RemoveJetpack();

    void RestoreFarmView();
    void SetShoulderView(float Distance);
    void LeaveFirstPerson();
    void UpdateExploreView(float DeltaSeconds);
    TWeakObjectPtr<USpringArmComponent> ExploreArm;
    TWeakObjectPtr<UCameraComponent> ExploreCamera;
    FRotator SavedArmRotation = FRotator::ZeroRotator;
    FVector SavedTargetOffset = FVector::ZeroVector;
    FVector SavedSocketOffset = FVector::ZeroVector;
    float SavedFov = 0.f;
    float SavedArmLength = 0.f;
    bool bSavedCollisionTest = false;
    bool bSavedAbsoluteRotation = false;
    bool bSavedUsePawnRotation = false;
    bool bFirstPerson = false;
    FName AimHint;
    double NextAimCheck = 0.;
    bool bReturnToShoulder = false;
    bool bLookingWithMouse = false;
    bool bSavedCameraLag = false;
    bool bSavedRotationLag = false;
    float ShoulderDistance = 325.f;
    float SavedWalkSpeed = 0.f;
    TWeakObjectPtr<UCharacterMovementComponent> WalkingMovement;

    TArray<TWeakObjectPtr<UMeshComponent>> WorldMeshes;

    TWeakObjectPtr<AActor> SelectedActor;
    FVector MoveDestination = FVector::ZeroVector;
    bool bMovingToDestination = false;
    void HandleExpeditionInteract();
    bool bBuildMode = false;
    bool bBuildPreviewValid = false;
    FVector BuildPreviewLocation = FVector::ZeroVector;
    FName BuildRecipeId = NAME_None;

    UPROPERTY(Transient)
    TObjectPtr<UInputMappingContext> FarmMapping;

    UPROPERTY(Transient)
    TObjectPtr<UInputAction> SelectAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> InteractAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> ContextAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> PanForwardAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> PanBackwardAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> PanLeftAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> PanRightAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> ZoomInAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> ZoomOutAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> BuildAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> UpgradeAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> CancelBuildAction;
    UPROPERTY(Transient)
    TObjectPtr<UInputAction> ExploreAction;

    void HandleSelect();
    void HandleContext();
    void HandleInteract();
    void HandleBuild();
    void HandleUpgrade();
    void HandleCancelBuild();
    void UpdateBuildPreview();
    void CancelBuildMode();
    void PanForward();
    void PanBackward();
    void PanLeft();
    void PanRight();
    void ZoomIn();
    void ZoomOut();
    void Pan(const FVector& Direction);
    void Zoom(float Delta);
    void ClearSelection();
};
