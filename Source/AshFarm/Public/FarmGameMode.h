#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FarmGameMode.generated.h"

/** Main-map rules that keep the existing top-down pawn and use farm controls. */
UCLASS()
class ASHFARM_API AFarmGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AFarmGameMode();
};
