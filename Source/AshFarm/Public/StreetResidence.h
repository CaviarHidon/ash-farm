#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "StreetResidence.generated.h"

class UStaticMeshComponent;
struct FStreamableHandle;

USTRUCT(BlueprintType)
struct FResidenceLamp
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category="Light") FVector Offset = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, Category="Light") float Lumens = 120;
    UPROPERTY(EditAnywhere, Category="Light") float Radius = 300;
    UPROPERTY(EditAnywhere, Category="Light") float Kelvin = 3400;
    UPROPERTY(EditAnywhere, Category="Light") bool bShadows = false;
};

/** A small persistent facade and collision hull. Fine geometry and lamps
 *  belong to the active visit only. All distances are measured at the door. */
UCLASS()
class ASHFARM_API AStreetResidence : public AActor
{
    GENERATED_BODY()

public:
    AStreetResidence();
    void BeginPlay() override;
    void Tick(float DeltaSeconds) override;
    void EndPlay(const EEndPlayReason::Type Reason) override;

    UPROPERTY(VisibleAnywhere, Category="Residence") TObjectPtr<UStaticMeshComponent> Facade;
    UPROPERTY(EditAnywhere, Category="Residence") FVector Entrance = FVector::ZeroVector;
    UPROPERTY(EditAnywhere, Category="Residence") TArray<FResidenceLamp> Lamps;
    UPROPERTY(EditAnywhere, Category="Residence") TArray<TSoftObjectPtr<UStaticMesh>> Details;

    UFUNCTION(BlueprintPure, Category="Residence")
    bool DetailsVisible() const { return !Visit.IsEmpty(); }

    UFUNCTION(BlueprintPure, Category="Residence")
    bool HasDetailRequest() const { return Request.IsValid(); }

private:
    void UpdateVisit();
    void Leave();
    void Release();
    TSharedPtr<FStreamableHandle> Request;
    UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Visit;
};
