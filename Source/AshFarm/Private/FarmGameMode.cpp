#include "FarmGameMode.h"
#include "FarmSeason.h"

#include "FarmEventHUD.h"
#include "FarmPlayerController.h"
#include "FarmStockRuleComponent.h"
#include "CombatSubsystem.h"
#include "UObject/ConstructorHelpers.h"

AFarmGameMode::AFarmGameMode()
{
    PlayerControllerClass = AFarmPlayerController::StaticClass();
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    GameStateClass=AFarmSeason::StaticClass();
    PlayerStateClass=AFarmLedger::StaticClass();
    HUDClass = AFarmEventHUD::StaticClass();
    StockRules = CreateDefaultSubobject<UFarmStockRuleComponent>(TEXT("StockRules"));
    static ConstructorHelpers::FClassFinder<APawn> PawnClass(TEXT("/Game/TopDown/Blueprints/BP_TopDownCharacter"));
    if (PawnClass.Succeeded())
    {
        DefaultPawnClass = PawnClass.Class;
    }
}

int32 AFarmGameMode::GetLowStockEventCount() const
{
    return StockRules->GetEventCount();
}

int32 AFarmGameMode::GetLowStockReminderCount() const
{
    return StockRules->GetReminderCount();
}
