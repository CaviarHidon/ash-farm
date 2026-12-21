#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GreylineRover.generated.h"

class ACharacter;
class UBoxComponent;
class USpotLightComponent;
class UStaticMeshComponent;

/** Kinematic electric utility vehicle. The origin is the centre of the four tyre contact patches. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AGreylineRover : public AActor
{
    GENERATED_BODY()

public:
    AGreylineRover();
    static AGreylineRover* Install(UWorld* World, bool bEstate = false);

    bool CanBoard(const ACharacter* Visitor) const;
    bool Board(ACharacter* Visitor, bool bFirstPerson);
    bool Dismount(bool bForce = false);
    bool Occupied() const { return Driver.IsValid(); }
    bool InCabin() const { return bCabin; }
    float SpeedKmh() const { return Speed * .036f; }
    void SetCabin(bool bEnable);
    void ChangeDistance(float Delta);
    void LookAround(float Yaw, float Pitch);
    /** Also used by the Main route regression to supply fixed-duration driving inputs. */
    UFUNCTION(BlueprintCallable, Category="Farm|Rover", meta=(DevelopmentOnly))
    void Drive(float Dt, float Throttle, float Turn, bool bBrake);

    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;

protected:
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    bool BindMeshes();
    bool FitTerrain(FVector& Origin, FRotator& Pose, bool bInitial);
    bool FindExit(FVector& Exit) const;
    void Park();
    void PoseWheels();
    void Step(float Dt, float Throttle, float Turn, bool bBrake);

    UPROPERTY(Transient)
    TObjectPtr<UBoxComponent> Hull;
    UPROPERTY(Transient)
    TObjectPtr<UStaticMeshComponent> Body;
    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> Wheels;
    UPROPERTY(Transient)
    TArray<TObjectPtr<USpotLightComponent>> Lamps;

    TWeakObjectPtr<ACharacter> Driver;
    FVector BoardingPoint = FVector::ZeroVector;
    bool bWasHidden = false;
    bool bHadCollision = true;
    bool bCabin = false;
    float Speed = 0.f;
    float Steer = 0.f;
    float ChaseDistance = 635.f;
    float LookYaw = 0.f;
    float LookPitch = 0.f;
    float PanHold = 0.f;
    float Spin[4]{};
    float Suspension[4]{};
};
