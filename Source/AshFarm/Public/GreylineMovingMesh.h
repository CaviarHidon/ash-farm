#pragma once

#include "CoreMinimal.h"
#include "Engine/StaticMeshActor.h"
#include "GreylineMovingMesh.generated.h"

/** Visual prop rotating about its authored pivot. The support owns collision. */
UCLASS()
class ASHFARM_API AGreylineMovingMesh : public AStaticMeshActor
{
    GENERATED_BODY()

public:
    AGreylineMovingMesh();
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditAnywhere, Category="Basin|Motion")
    FVector LocalAxis = FVector::UpVector;

    UPROPERTY(EditAnywhere, Category="Basin|Motion")
    float DegreesPerSecond = 0.f;

    UPROPERTY(EditAnywhere, Category="Basin|Motion")
    float LiftCm = 0.f;

    UPROPERTY(EditAnywhere, Category="Basin|Motion", meta=(ClampMin="0.1"))
    float PeriodSeconds = 8.f;

protected:
    virtual void BeginPlay() override;

private:
    FTransform RestPose;
    double Elapsed = 0.;
};
