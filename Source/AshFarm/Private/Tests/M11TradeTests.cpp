#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "AshFarmInventorySubsystem.h"
#include "CombatSubsystem.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "FarmSeason.h"
#include "PlantBed.h"
#include "Tests/AutomationCommon.h"
#include "Tests/FarmEventTestListener.h"
#include "TradeSubsystem.h"

namespace M11Tests
{
    constexpr auto Flags = EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter;

    struct FMarket
    {
        FTestWorldWrapper Fixture;
        UWorld* World = nullptr;
        AFarmSeason* Season = nullptr;
        AFarmLedger* Ledger = nullptr;
        UAshFarmInventorySubsystem* Stock = nullptr;
        UTradeSubsystem* Trade = nullptr;
        UFarmEventTestListener* Completed = nullptr;
        UFarmEventTestListener* Restocked = nullptr;
        UFarmEventTestListener* Warehouse = nullptr;

        bool Create(FAutomationTestBase& Test)
        {
            if (!Fixture.CreateTestWorld(EWorldType::Game) || !Fixture.BeginPlayInTestWorld())
            {
                Fixture.ForwardErrorMessages(&Test);
                return false;
            }
            World = Fixture.GetTestWorld();
            Season = World->GetGameState<AFarmSeason>();
            if (!Season) Season = World->SpawnActor<AFarmSeason>();
            Ledger = World->SpawnActor<AFarmLedger>();
            Stock = World->GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
            Trade = World->GetSubsystem<UTradeSubsystem>();
            auto* Bus = World->GetSubsystem<UFarmEventSubsystem>();
            if (!Test.TestTrue(TEXT("Market dependencies exist"), Season && Ledger && Stock && Trade && Bus))
                return false;

            auto* Combat = World->GetSubsystem<UCombatSubsystem>();
            if (!Test.TestNotNull(TEXT("Expedition supplies available"), Combat)) return false;
            Combat->RegisterCombatResources();
            Trade->StartSeason(Season, Ledger, Stock);
            if (!Test.TestEqual(TEXT("Crops and expedition sales loaded"), Trade->GetOffers().Num(), 11)) return false;
            if (!Test.TestTrue(TEXT("Both combat resources listed"),
                Remaining(TEXT("Scrap")) != INDEX_NONE && Remaining(TEXT("Maw_Trophy")) != INDEX_NONE)) return false;

            auto Listen = [Bus](FGameplayTag Tag) -> UFarmEventTestListener*
            {
                auto* Channel = Bus->GetChannel(Tag);
                if (!Channel) return nullptr;
                auto* Listener = NewObject<UFarmEventTestListener>(Bus);
                Channel->OnEvent.AddUniqueDynamic(Listener, &UFarmEventTestListener::Record);
                return Listener;
            };
            Completed = Listen(FarmEvents::TradeCompleted());
            Restocked = Listen(FarmEvents::TradeRestocked());
            Warehouse = Listen(FarmEvents::StockChanged());
            return Test.TestTrue(TEXT("Trade and stock channels ready"), Completed && Restocked && Warehouse);
        }

        int32 Remaining(FName Id) const
        {
            for (const FTradeOffer& Offer : Trade->GetOffers())
                if (Offer.ResourceId == Id) return Offer.RemainingStock;
            return INDEX_NONE;
        }
    };
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM11EconomicCycle, "AshFarm.M11.HarvestSellBuyReplant", M11Tests::Flags)

bool FM11EconomicCycle::RunTest(const FString& Parameters)
{
    M11Tests::FMarket Market;
    if (!Market.Create(*this)) return false;
    const FName Seeds(TEXT("Seed_Carrot"));
    const FName Produce(TEXT("Crop_Carrot"));
    auto* Bed = Market.World->SpawnActor<APlantBed>();
    if (!TestNotNull(TEXT("Bed created"), Bed)) return false;
    Bed->PlantConfigTable = LoadObject<UDataTable>(nullptr, TEXT("/Game/0_/Data/DT_Plants.DT_Plants"));
    Market.Stock->RemoveResource(Seeds, Market.Stock->GetQuantity(Seeds) - 1);
    if (!TestTrue(TEXT("Sow last carrot seed"), Bed->PlantSeed(TEXT("Carrot")))) return false;
    Bed->Moisture = 100;
    Bed->AdvancePlantGrowth(10000);
    if (!TestTrue(TEXT("Harvest into shared stock"), Bed->HarvestToWarehouse())) return false;

    TestFalse(TEXT("Cannot replant until seeds are purchased"), Bed->PlantSeed(TEXT("Carrot")));
    TestTrue(TEXT("Sell entire harvest"), Market.Trade->Sell(Produce, 3));
    TestEqual(TEXT("Revenue"), Market.Ledger->GetBalance(), 30);
    TestEqual(TEXT("Warehouse emptied"), Market.Stock->GetQuantity(Produce), 0);
    TestEqual(TEXT("Shop received the batch"), Market.Remaining(Produce), 3);
    TestFalse(TEXT("Repeated sale is rejected"), Market.Trade->Sell(Produce, 3));

    bool bStockObserved = false;
    bool bCashObserved = false;
    auto Settled = [&]()
    {
        return Market.Ledger->GetBalance() == 18 && Market.Stock->GetQuantity(Seeds) == 1
            && Market.Remaining(Seeds) == 7;
    };
    Market.Warehouse->AfterRecord = [&](const FFarmEvent&)
    {
        bStockObserved = Settled() && !Market.Trade->Buy(Seeds, 1);
    };
    const FDelegateHandle Handle = Market.Ledger->Changed.AddLambda([&]() { bCashObserved = Settled(); });
    const bool bBought = Market.Trade->Buy(Seeds, 1);
    Market.Warehouse->AfterRecord = nullptr;
    Market.Ledger->Changed.Remove(Handle);
    TestTrue(TEXT("Both listeners observe all three changes and cannot recursively debit"),
        bBought && bStockObserved && bCashObserved);
    if (!TestEqual(TEXT("One event per completed trade"), Market.Completed->Received.Num(), 2)) return false;
    const FFarmEvent& Purchase = Market.Completed->Received.Last();
    TestTrue(TEXT("Event carries resource ID and money before and after"),
        Purchase.Source == Market.Trade && Purchase.ItemId == Seeds &&
        Purchase.PreviousValue == 30 && Purchase.Value == 18);
    TestTrue(TEXT("Replant with bought seed"), Bed->PlantSeed(TEXT("Carrot")));
    TestEqual(TEXT("Exactly one seed consumed"), Market.Stock->GetQuantity(Seeds), 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM11TradeBoundaries, "AshFarm.M11.RejectedTransactions", M11Tests::Flags)

bool FM11TradeBoundaries::RunTest(const FString& Parameters)
{
    M11Tests::FMarket Market;
    if (!Market.Create(*this)) return false;
    const FName Wood(TEXT("Wood"));
    const int32 Before = Market.Stock->GetUsedCapacity();
    const int32 Owned = Market.Stock->GetQuantity(Wood);
    const int32 Listed = Market.Remaining(Wood);
    TestFalse(TEXT("Not enough credits"), Market.Trade->Buy(Wood, 1));
    TestTrue(TEXT("Fund account"), Market.Ledger->AddFunds(MAX_int32));
    TestFalse(TEXT("Unknown resource"), Market.Trade->Buy(TEXT("Unknown"), 1));
    TestFalse(TEXT("Zero order"), Market.Trade->Buy(Wood, 0));
    TestFalse(TEXT("Negative quantity"), Market.Trade->Sell(Wood, MIN_int32));
    TestFalse(TEXT("No sale for an unaccepted item"), Market.Trade->Sell(TEXT("Seed_Carrot"), 1));
    TestFalse(TEXT("Cannot buy produce"), Market.Trade->Buy(TEXT("Crop_Carrot"), 1));
    TestFalse(TEXT("Not enough shop stock"), Market.Trade->Buy(Wood, Listed + 1));
    TestFalse(TEXT("Not enough farm stock"), Market.Trade->Sell(Wood, Owned + 1));
    TestFalse(TEXT("Account overflow"), Market.Trade->Sell(Wood, 1));
    TestTrue(TEXT("Leave one slot"), Market.Stock->SetCapacity(Before + 1));
    TestFalse(TEXT("Reject whole order when only part would fit"), Market.Trade->Buy(Wood, 2));
    Market.Season->Result = TEXT("Recovered");
    TestFalse(TEXT("No orders after the game ends"), Market.Trade->Buy(Wood, 1));
    TestFalse(TEXT("Failure explanation available"), Market.Trade->GetLastMessage().IsEmpty());
    TestEqual(TEXT("Unchanged money"), Market.Ledger->GetBalance(), MAX_int32);
    TestEqual(TEXT("Unchanged warehouse"), Market.Stock->GetUsedCapacity(), Before);
    TestEqual(TEXT("Unchanged goods"), Market.Stock->GetQuantity(Wood), Owned);
    TestEqual(TEXT("Unchanged shop"), Market.Remaining(Wood), Listed);
    TestEqual(TEXT("No stock event"), Market.Warehouse->Received.Num(), 0);
    TestEqual(TEXT("No completed trade event"), Market.Completed->Received.Num(), 0);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FM11DailyStock, "AshFarm.M11.DailyStock", M11Tests::Flags)

bool FM11DailyStock::RunTest(const FString& Parameters)
{
    M11Tests::FMarket Market;
    if (!Market.Create(*this)) return false;
    const FName Seeds(TEXT("Seed_Carrot"));
    Market.Ledger->AddFunds(100);
    TestTrue(TEXT("Buy all daily seeds"), Market.Trade->Buy(Seeds, 8));
    Market.Trade->StartSeason(Market.Season, Market.Ledger, Market.Stock);
    TestEqual(TEXT("Same season does not refill stock"), Market.Remaining(Seeds), 0);
    TestFalse(TEXT("Can no longer buy"), Market.Trade->Buy(Seeds, 1));
    TestTrue(TEXT("Sell some wood"), Market.Trade->Sell(TEXT("Wood"), 2));
    const int32 Used = Market.Stock->GetUsedCapacity();
    const int32 Balance = Market.Ledger->GetBalance();
    Market.Season->Day = 2;
    Market.Season->DayChanged.Broadcast(2);
    TestEqual(TEXT("New day's retail stock"), Market.Remaining(Seeds), 8);
    TestEqual(TEXT("Shop's extra purchased wood is cleared"), Market.Remaining(TEXT("Wood")), 12);
    TestEqual(TEXT("No free goods added to farm"), Market.Stock->GetUsedCapacity(), Used);
    TestEqual(TEXT("No change to funds"), Market.Ledger->GetBalance(), Balance);
    TestTrue(TEXT("Purchase after restock"), Market.Trade->Buy(Seeds, 1));
    Market.Season->DayChanged.Broadcast(2);
    Market.Season->DayChanged.Broadcast(1);
    TestEqual(TEXT("Duplicate or stale day cannot refill again"), Market.Remaining(Seeds), 7);
    if (!TestEqual(TEXT("Restock published once"), Market.Restocked->Received.Num(), 1)) return false;
    const FFarmEvent& Event = Market.Restocked->Received[0];
    TestTrue(TEXT("Restock event identifies day change"), Event.PreviousValue == 1 && Event.Value == 2);
    return true;
}

#endif
