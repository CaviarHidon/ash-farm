#include "FarmStockRuleComponent.h"

#include "AshFarmInventorySubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "FarmEventSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogFarmStockRules, Log, All);

void UFarmStockRuleComponent::BeginPlay()
{
    Super::BeginPlay();
    UFarmEventSubsystem* Bus = GetWorld()->GetSubsystem<UFarmEventSubsystem>();
    if (!Bus) return;
    LowChannel = Bus->GetChannel(FarmEvents::StockLow());
    StockChannel = Bus->GetChannel(FarmEvents::StockChanged());
    if (LowChannel.IsValid()) LowChannel->OnEvent.AddUniqueDynamic(this, &UFarmStockRuleComponent::OnStockLow);
    if (StockChannel.IsValid()) StockChannel->OnEvent.AddUniqueDynamic(this, &UFarmStockRuleComponent::OnStockChanged);
}

void UFarmStockRuleComponent::OnStockLow(const FFarmEvent& Event)
{
    ++EventCount;
    FTimerHandle& Handle = Pending.FindOrAdd(Event.ItemId);
    FTimerDelegate Callback = FTimerDelegate::CreateUObject(this, &UFarmStockRuleComponent::DeliverReminder, Event.ItemId);
    GetWorld()->GetTimerManager().SetTimer(Handle, Callback, 0.75f, false);
}

void UFarmStockRuleComponent::OnStockChanged(const FFarmEvent& Event)
{
    FTimerHandle* Handle = Pending.Find(Event.ItemId);
    if (!Handle) return;
    int32 Threshold = 0;
    UFarmEventSubsystem* Bus = GetWorld()->GetSubsystem<UFarmEventSubsystem>();
    if (Bus && Bus->GetStockLowThreshold(Event.ItemId, Threshold) && Event.Value > Threshold)
    {
        GetWorld()->GetTimerManager().ClearTimer(*Handle);
        Pending.Remove(Event.ItemId);
    }
}

void UFarmStockRuleComponent::DeliverReminder(FName ResourceId)
{
    Pending.Remove(ResourceId);
    UWorld* World = GetWorld();
    UFarmEventSubsystem* Bus = World ? World->GetSubsystem<UFarmEventSubsystem>() : nullptr;
    UAshFarmInventorySubsystem* Inventory = UGameInstance::GetSubsystem<UAshFarmInventorySubsystem>(World ? World->GetGameInstance() : nullptr);
    int32 Threshold = 0;
    if (!Bus || !Inventory || !Bus->GetStockLowThreshold(ResourceId, Threshold)) return;
    const int32 Quantity = Inventory->GetQuantity(ResourceId);
    if (Quantity > Threshold) return;

    ++ReminderCount;
    const FString Message = FString::Printf(TEXT("Low stock   %s   %d left"), *Inventory->ResourceLabel(ResourceId), Quantity);
    UE_LOG(LogFarmStockRules, Display, TEXT("%s"), *Message);
    if (APlayerController* Controller = World->GetFirstPlayerController())
    {
        Controller->ClientMessage(Message);
    }
}

void UFarmStockRuleComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    if (LowChannel.IsValid()) LowChannel->OnEvent.RemoveDynamic(this, &UFarmStockRuleComponent::OnStockLow);
    if (StockChannel.IsValid()) StockChannel->OnEvent.RemoveDynamic(this, &UFarmStockRuleComponent::OnStockChanged);
    LowChannel.Reset();
    StockChannel.Reset();
    if (UWorld* World = GetWorld())
    {
        for (auto& Reminder : Pending)
        {
            World->GetTimerManager().ClearTimer(Reminder.Value);
        }
    }
    Pending.Reset();
    Super::EndPlay(Reason);
}
