#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "FarmPlayerController.generated.h"

class UInputAction;
class UInputMappingContext;

/** Mouse selection and keyboard camera controls for the farm map. */
UCLASS()
class ASHFARM_API AFarmPlayerController : public APlayerController
{
    GENERATED_BODY()

public:
    AFarmPlayerController();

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

    virtual void Tick(float DeltaSeconds) override;

protected:
    virtual void SetupInputComponent() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    TWeakObjectPtr<AActor> SelectedActor;
    FVector MoveDestination = FVector::ZeroVector;
    bool bMovingToDestination = false;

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

    void HandleSelect();
    void HandleContext();
    void HandleInteract();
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
