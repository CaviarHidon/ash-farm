#if WITH_EDITOR
#include "FarmTerminal.h"
#include "FarmPlayerController.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "UnrealClient.h"
#include "TimerManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "HAL/IConsoleManager.h"

// Run only in a dedicated development game window. Never close the user's editor.
static FAutoConsoleCommandWithWorld CheckGreylineLayout(TEXT("Greyline.CheckLayout"),
    TEXT("Capture the inventory panel in a dedicated -game -GreylineCheck run"),
    FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
{
    if (!World || World->WorldType!=EWorldType::Game || !FParse::Param(FCommandLine::Get(),TEXT("GreylineCheck"))) return;
    FTimerHandle Start;
    World->GetTimerManager().SetTimer(Start,FTimerDelegate::CreateWeakLambda(World,[World]()
    {
        auto* PC=Cast<AFarmPlayerController>(World->GetFirstPlayerController());
        if (!PC || !PC->Terminal) return;
        PC->Terminal->Command("TestInventoryClick");
        FTimerHandle Capture;
        World->GetTimerManager().SetTimer(Capture,FTimerDelegate::CreateWeakLambda(PC,[PC]()
        {
            if (PC->Terminal && PC->Terminal->GetPage()=="Stock")
            {
                PC->Terminal->Command("Capture");
                int32 X,Y;
                PC->GetViewportSize(X,Y);
                UE_LOG(LogTemp,Display,TEXT("GREYLINE_STOCK %d %d"),X,Y);
            }
            UKismetSystemLibrary::QuitGame(PC,PC,EQuitPreference::Quit,false);
        }),.5f,false);
    }),2.f,false);
}));
#endif
