#include "FarmEventSubsystem.h"

namespace FarmEvents
{
    FGameplayTag CropMatured()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Crop.Matured"));
        return Tag;
    }

    FGameplayTag PumpWaterChanged()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Pump.WaterChanged"));
        return Tag;
    }

    FGameplayTag PumpWaterLow()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Pump.WaterLow"));
        return Tag;
    }

    FGameplayTag PumpDurabilityChanged()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Pump.DurabilityChanged"));
        return Tag;
    }

    FGameplayTag PumpDurabilityLow()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Pump.DurabilityLow"));
        return Tag;
    }

    FGameplayTag PumpBroken()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Pump.Broken"));
        return Tag;
    }

    FGameplayTag StockChanged()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Inventory.StockChanged"));
        return Tag;
    }

    FGameplayTag StockLow()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Inventory.StockLow"));
        return Tag;
    }

    FGameplayTag CapacityChanged()
    {
        static const FGameplayTag Tag = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event.Inventory.CapacityChanged"));
        return Tag;
    }
}

bool UFarmEventSubsystem::DoesSupportWorldType(EWorldType::Type WorldType) const
{
    return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

UFarmEventChannel* UFarmEventSubsystem::GetChannel(FGameplayTag Tag)
{
    static const FGameplayTag Root = FGameplayTag::RequestGameplayTag(TEXT("Farm.Event"));
    if (bShuttingDown || Tag == Root || !Tag.MatchesTag(Root)) return nullptr;
    TObjectPtr<UFarmEventChannel>& Channel = Channels.FindOrAdd(Tag);
    if (!Channel) Channel = NewObject<UFarmEventChannel>(this);
    return Channel;
}

void UFarmEventSubsystem::Publish(const FFarmEvent& Event)
{
    if (bShuttingDown) return;
    if (Event.Source && (!IsValid(Event.Source) || Event.Source->GetWorld() != GetWorld())) return;

    if (UFarmEventChannel* Channel = Channels.FindRef(Event.Tag))
    {
        Channel->OnEvent.Broadcast(Event);
    }
}

void UFarmEventSubsystem::Deinitialize()
{
    bShuttingDown = true;
    for (const auto& Pair : Channels)
    {
        Pair.Value->OnEvent.Clear();
    }
    Channels.Empty();
    Super::Deinitialize();
}
