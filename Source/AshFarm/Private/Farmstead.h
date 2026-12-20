#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"

class APlantBed;
namespace Farmstead
{
    bool Install(UWorld* World);
    void LabWindows(AActor* Owner);
    void Refresh(APlantBed* Bed,UStaticMesh* Mesh);
    constexpr double HalfLength=850, HalfWidth=670;
    inline FVector WorkingExtent(const AActor* Bed)
    {
        return Bed && Bed->ActorHasTag("ProductionField")?FVector(HalfLength,HalfWidth,0):FVector(220,394,0);
    }
}
