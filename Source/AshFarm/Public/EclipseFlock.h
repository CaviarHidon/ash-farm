#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EclipseFlock.generated.h"

class UInstancedStaticMeshComponent;

/** Three migratory ray families. Spawn at the basin origin, X north, Y east. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AEclipseFlock : public AActor
{
    GENERATED_BODY()

public:
    AEclipseFlock();
    void SetPollution(int32 Percent);
    virtual void Tick(float DeltaSeconds) override;

private:
    UPROPERTY(Transient)
    TArray<TObjectPtr<UInstancedStaticMeshComponent>> Parts;

    void LoadParts();

    double Progress[3]{};
    float Beat = 0.f;
    float Turn = 0.f;
    int32 Pollution = 100;
    bool bLoaded = false;
};
