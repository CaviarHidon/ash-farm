#include "FarmGameMode.h"

#include "FarmPlayerController.h"
#include "UObject/ConstructorHelpers.h"

AFarmGameMode::AFarmGameMode()
{
    PlayerControllerClass = AFarmPlayerController::StaticClass();
    static ConstructorHelpers::FClassFinder<APawn> PawnClass(TEXT("/Game/TopDown/Blueprints/BP_TopDownCharacter"));
    if (PawnClass.Succeeded())
    {
        DefaultPawnClass = PawnClass.Class;
    }
}
