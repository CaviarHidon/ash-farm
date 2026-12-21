#include "TradeSubsystem.h"

#include "AshFarmInventorySubsystem.h"
#include "Engine/World.h"
#include "FarmEventSubsystem.h"
#include "FarmSeason.h"
#include "Kismet/GameplayStatics.h"

namespace
{
    void PublishTrade(UTradeSubsystem& Source, FGameplayTag Tag, FName Item, int32 Before, int32 After)
    {
        if (auto* Events = Source.GetWorld()->GetSubsystem<UFarmEventSubsystem>())
        {
            FFarmEvent Event;
            Event.Tag = Tag;
            Event.Source = &Source;
            Event.ItemId = Item;
            Event.PreviousValue = Before;
            Event.Value = After;
            Events->Publish(Event);
        }
    }
}

void UTradeSubsystem::StartSeason(AFarmSeason* Season, AFarmLedger* Ledger, UAshFarmInventorySubsystem* Inventory)
{
    if (bSettling) return;
    if (Season && Calendar.Get() == Season && Account.Get() == Ledger && Stock.Get() == Inventory && !Offers.IsEmpty())
        return; // Reopening a station must not refill it.

    TGuardValue<bool> Guard(bSettling, true);
    Unbind();
    if (!IsValid(Season) || !IsValid(Ledger) || !IsValid(Inventory)
        || Season->GetWorld() != GetWorld() || Ledger->GetWorld() != GetWorld())
    {
        Reject(TEXT("Waiting for farm account"));
        return;
    }

    const UDataTable* Table = TradeTable.LoadSynchronous();
    if (!Table || Table->GetRowStruct() != FTradeItemConfig::StaticStruct())
    {
        UE_LOG(LogTemp, Warning, TEXT("M11 invalid trade table %s"), *TradeTable.ToString());
        Reject(TEXT("Price list unavailable"));
        return;
    }

    const TArray<FAshFarmInventoryEntry> Resources = Inventory->GetEntries(NAME_None, true);
    TSet<FName> Listed;
    for (FName Row : Table->GetRowNames())
    {
        const auto* Item = Table->FindRow<FTradeItemConfig>(Row, TEXT("M11 trade"));
        if (!Item) continue;
        const auto* Resource = Resources.FindByPredicate(
            [Item](const FAshFarmInventoryEntry& Entry) { return Entry.ResourceId == Item->ResourceId; });
        if (!Resource || Listed.Contains(Item->ResourceId) || Item->DailyStock < 0
            || Item->BuyPrice < 0 || Item->SellPrice < 0 || (Item->bAcceptSales && !Item->SellPrice)
            || (!Item->BuyPrice && !Item->bAcceptSales)
            || (Item->bAcceptSales && Item->BuyPrice && Item->SellPrice > Item->BuyPrice))
        {
            UE_LOG(LogTemp, Warning, TEXT("M11 skipped invalid trade row %s"), *Row.ToString());
            continue;
        }

        Listed.Add(Item->ResourceId);
        FTradeOffer& Offer = Offers.AddDefaulted_GetRef();
        static_cast<FTradeItemConfig&>(Offer) = *Item;
        Offer.DisplayName = Resource->DisplayName;
        Offer.RemainingStock = Item->DailyStock;
    }
    if (Offers.IsEmpty())
    {
        Reject(TEXT("No valid offers"));
        return;
    }
    Calendar = Season;
    Account = Ledger;
    Stock = Inventory;
    StockDay = Season->Day;
    Season->DayChanged.AddUObject(this, &UTradeSubsystem::Restock);
    Changed.Broadcast();
}

void UTradeSubsystem::Unbind()
{
    if (auto* Previous = Calendar.Get()) Previous->DayChanged.RemoveAll(this);
    Calendar.Reset();
    Account.Reset();
    Stock.Reset();
    Offers.Reset();
    LastMessage.Reset();
    StockDay = 0;
}

void UTradeSubsystem::OnWorldEndPlay(UWorld& InWorld)
{
    Unbind();
    Super::OnWorldEndPlay(InWorld);
}

void UTradeSubsystem::Deinitialize()
{
    Unbind();
    Changed.Clear();
    Super::Deinitialize();
}

TArray<FTradeOffer> UTradeSubsystem::GetOffers() const
{
    const auto* Inventory = Stock.Get();
    if (!Inventory || !Account.IsValid() || !Calendar.IsValid()) return {};
    TArray<FTradeOffer> Result = Offers;
    for (auto& Offer : Result) Offer.OwnedQuantity = Inventory->GetQuantity(Offer.ResourceId);
    return Result;
}

void UTradeSubsystem::Restock(int32 Day)
{
    if (Day <= StockDay || !Calendar.IsValid() || !Calendar->Result.IsNone()) return;
    TGuardValue<bool> Guard(bSettling, true);
    const int32 Previous = StockDay;
    StockDay = Day;
    for (auto& Offer : Offers) Offer.RemainingStock = Offer.DailyStock;
    LastMessage = FString::Printf(TEXT("Day %d    Trade post restocked"), Day);
    PublishTrade(*this, FarmEvents::TradeRestocked(), NAME_None, Previous, Day);
    Changed.Broadcast();
}

bool UTradeSubsystem::Buy(FName ResourceId, int32 Quantity)
{
    return Transact(ResourceId, Quantity, true);
}

bool UTradeSubsystem::Sell(FName ResourceId, int32 Quantity)
{
    return Transact(ResourceId, Quantity, false);
}

bool UTradeSubsystem::Reject(const TCHAR* Reason)
{
    LastMessage = Reason;
    Changed.Broadcast();
    return false;
}

bool UTradeSubsystem::Transact(FName ResourceId, int32 Quantity, bool bBuying)
{
    if (bSettling) return false; // Never recurse into the notification that called us.
    TGuardValue<bool> Guard(bSettling, true);
    auto* Ledger = Account.Get();
    auto* Inventory = Stock.Get();
    if (!Ledger || !Inventory || !Calendar.IsValid()) return Reject(TEXT("Trade post disconnected"));
    if (!Calendar->Result.IsNone()) return Reject(TEXT("Season over. Trade closed."));
    if (UGameplayStatics::IsGamePaused(this)) return Reject(TEXT("Resume to trade"));
    if (Quantity <= 0) return Reject(TEXT("Enter a positive quantity"));

    auto* Offer = Offers.FindByPredicate(
        [ResourceId](const FTradeOffer& Entry) { return Entry.ResourceId == ResourceId; });
    if (!Offer || !Inventory->HasResource(ResourceId)) return Reject(TEXT("Item unavailable"));

    if (bBuying)
    {
        if (!Offer->BuyPrice) return Reject(TEXT("Sell only"));
        if (Quantity > Offer->RemainingStock) return Reject(TEXT("Post out of stock. Restocks tomorrow."));
        if (Quantity > Inventory->GetFreeCapacity()) return Reject(TEXT("Storage full"));
    }
    else
    {
        if (!Offer->bAcceptSales) return Reject(TEXT("Post does not buy this item"));
        if (Quantity > Inventory->GetQuantity(ResourceId)) return Reject(TEXT("Not enough in storage"));
        if (Quantity > MAX_int32 - Offer->RemainingStock) return Reject(TEXT("Post inventory full"));
    }

    const int64 Total = static_cast<int64>(bBuying ? Offer->BuyPrice : Offer->SellPrice) * Quantity;
    if (Total > MAX_int32) return Reject(TEXT("Trade exceeds limit"));
    const int32 Delta = static_cast<int32>(bBuying ? -Total : Total);
    const int32 Before = Ledger->GetBalance();

    // The ledger is the last fallible operation. Nobody can observe a change
    // until the exact (pre-validated) stock delta has also been applied.
    if (!Ledger->PostBalanceDelta(Delta))
        return Reject(bBuying ? TEXT("Insufficient funds") : TEXT("Balance would exceed limit"));

    const int32 Units = bBuying ? Quantity : -Quantity;
    Offer->RemainingStock -= Units;
    LastMessage = FString::Printf(TEXT("%s %s x%d    Funds %+d"),
        bBuying ? TEXT("Bought") : TEXT("Sold"), *Offer->DisplayName.ToString(), Quantity, Delta);
    if (LastMessage.Len() > 49) LastMessage = FString::Printf(TEXT("Trade complete    Funds %+d"), Delta);
    Inventory->ApplyStockDelta(ResourceId, Units);
    if (IsValid(Ledger)) Ledger->Changed.Broadcast();
    PublishTrade(*this, FarmEvents::TradeCompleted(), ResourceId, Before, Before + Delta);
    Changed.Broadcast();
    return true;
}
