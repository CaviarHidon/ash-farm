#include "FarmEventHUD.h"
#include "FarmPlayerController.h"
#include "FarmTerminal.h"
#include "ExpeditionLoadout.h"

#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FarmEventSubsystem.h"
#include "HandPump.h"
#include "PlantBase.h"
#include "PlantBed.h"
#include "TimerManager.h"

void AFarmEventHUD::BeginPlay()
{
    Super::BeginPlay();
    OpenHints();
}

void AFarmEventHUD::EndPlay(const EEndPlayReason::Type Reason)
{
    CloseHints();
    Super::EndPlay(Reason);
}

void AFarmEventHUD::OpenHints()
{
    UWorld* World = GetWorld();
    if (bHintsOpen || !World || !World->IsGameWorld() || IsActorBeingDestroyed()) return;
    UFarmEventSubsystem* Bus = World->GetSubsystem<UFarmEventSubsystem>();
    if (!Bus) return;
    MatureChannel = Bus->GetChannel(FarmEvents::CropMatured());
    WaterChannel = Bus->GetChannel(FarmEvents::PumpWaterChanged());
    if (!MatureChannel.IsValid() || !WaterChannel.IsValid()) return;
    MatureChannel->OnEvent.AddUniqueDynamic(this, &AFarmEventHUD::OnMature);
    WaterChannel->OnEvent.AddUniqueDynamic(this, &AFarmEventHUD::OnWaterChanged);
    bHintsOpen = true;
    ReadSnapshot();
    // A HUD can start before the placed wells have applied their configured initial water.
    if (!World->HasBegunPlay())
    {
        InitialSnapshotTimer = GetWorldTimerManager().SetTimerForNextTick(this, &AFarmEventHUD::ReadSnapshot);
    }
}

void AFarmEventHUD::CloseHints()
{
    if (MatureChannel.IsValid()) MatureChannel->OnEvent.RemoveDynamic(this, &AFarmEventHUD::OnMature);
    if (WaterChannel.IsValid()) WaterChannel->OnEvent.RemoveDynamic(this, &AFarmEventHUD::OnWaterChanged);
    MatureChannel.Reset();
    WaterChannel.Reset();
    for (const auto& Entry : WaterByPump)
    {
        if (AHandPump* Pump = Entry.Key.Get())
        {
            Pump->OnDestroyed.RemoveDynamic(this, &AFarmEventHUD::OnPumpDestroyed);
        }
    }
    WaterByPump.Reset();
    if (GetWorld())
    {
        GetWorldTimerManager().ClearTimer(InitialSnapshotTimer);
        GetWorldTimerManager().ClearTimer(MaturityTimer);
    }
    bHintsOpen = false;
    WaterText.Reset();
    MaturityText.Reset();
}

void AFarmEventHUD::ReadSnapshot()
{
    if (!bHintsOpen) return;
    for (TActorIterator<AHandPump> It(GetWorld()); It; ++It)
    {
        TrackPump(*It, It->GetCurrentWater());
    }
    FormatWaterText();
    TArray<FString> Beds;
    for (TActorIterator<APlantBed> It(GetWorld()); It; ++It)
    {
        if (IsValid(It->CurrentPlant) && It->CurrentPlant->IsMature())
        {
            Beds.Add(FString::Printf(TEXT("%d（%s）"), It->BedID, *It->CurrentPlant->GetYield().CropRow.ToString()));
        }
    }
    if (!Beds.IsEmpty())
    {
        Beds.Sort();
        ShowMaturityText(FString::Printf(TEXT("已成熟的床位：%s"), *FString::Join(Beds, TEXT("、"))));
    }
}

void AFarmEventHUD::TrackPump(AHandPump* Pump, double Water)
{
    Pump->OnDestroyed.AddUniqueDynamic(this, &AFarmEventHUD::OnPumpDestroyed);
    WaterByPump.Add(Pump, Water);
}

void AFarmEventHUD::FormatWaterText()
{
    TArray<FString> Wells;
    for (const auto& Entry : WaterByPump)
    {
        if (AHandPump* Pump = Entry.Key.Get())
        {
            Wells.Add(FString::Printf(TEXT("%s  %s"), *Pump->GetActorNameOrLabel(), *FString::SanitizeFloat(Entry.Value, 0)));
        }
    }
    Wells.Sort();
    WaterText = Wells.IsEmpty() ? FString() : FString::Printf(TEXT("井水量：%s"), *FString::Join(Wells, TEXT("、")));
}

void AFarmEventHUD::OnPumpDestroyed(AActor* Actor)
{
    WaterByPump.Remove(CastChecked<AHandPump>(Actor));
    FormatWaterText();
}

void AFarmEventHUD::OnWaterChanged(const FFarmEvent& Event)
{
    AHandPump* Pump = Cast<AHandPump>(Event.Source);
    if (!bHintsOpen || !IsValid(Pump) || Pump->IsActorBeingDestroyed()) return;
    ++EventCount;
    TrackPump(Pump, Event.Value);
    FormatWaterText();
}

void AFarmEventHUD::OnMature(const FFarmEvent& Event)
{
    if (!bHintsOpen) return;
    ++EventCount;
    ShowMaturityText(FString::Printf(TEXT("床位 %d 的 %s 已成熟"), Event.BedId, *Event.ItemId.ToString()));
}

void AFarmEventHUD::ShowMaturityText(FString Text)
{
    MaturityText = MoveTemp(Text);
    GetWorldTimerManager().SetTimer(MaturityTimer, this, &AFarmEventHUD::ClearMaturityText, 5.0f, false);
}

void AFarmEventHUD::ClearMaturityText()
{
    MaturityText.Reset();
}

void AFarmEventHUD::DrawHUD()
{
    Super::DrawHUD();
    if (!bHintsOpen || !Canvas) return;
    auto* PC=Cast<AFarmPlayerController>(GetOwningPlayerController());
    if (PC && PC->Terminal && PC->Terminal->Modal()) return;
    const float Y=FMath::Max(12.0f,Canvas->ClipY-106.0f);
    DrawText(WaterText,FLinearColor::White,20.0f,Y);
    DrawText(MaturityText,FLinearColor::Yellow,20.0f,Y+24.0f);
    if (PC && PC->Exploring())
    {
        const auto* Kit=PC->GetExpeditionLoadout();
        if (Kit)
        {
            const FString State=FString::Printf(TEXT("灰线  %s   HP %d/100   弹药 %s   包 水%d 木%d 废料%d 战利品%d"),
                Kit->HasRifle()?TEXT("步枪"):TEXT("无武器"),FMath::RoundToInt(Kit->GetHealth()),
                Kit->HasRifle()?*FString::Printf(TEXT("%d"),Kit->GetAmmo()):TEXT("--"),
                Kit->GetCarryQuantity(TEXT("Water")),Kit->GetCarryQuantity(TEXT("Wood")),
                Kit->GetCarryQuantity(TEXT("Scrap")),Kit->GetCarryQuantity(TEXT("Maw_Trophy")));
            DrawText(State,FLinearColor(0.91f,0.83f,0.67f),20.0f,Canvas->ClipY-32.0f);
        }
    }
}
