#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "Subsystems/WorldSubsystem.h"
#include "TradeSubsystem.generated.h"

class AFarmLedger;
class AFarmSeason;
class UAshFarmInventorySubsystem;

/** Prices are from the farmer's perspective. A zero buy price means no retail sale. */
USTRUCT(BlueprintType)
struct ASHFARM_API FTradeItemConfig : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Trade")
    FName ResourceId;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Trade", meta=(ClampMin="0"))
    int32 BuyPrice = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Trade", meta=(ClampMin="0"))
    int32 SellPrice = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Trade", meta=(ClampMin="0"))
    int32 DailyStock = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Trade")
    bool bAcceptSales = false;
};

/** A snapshot for the terminal. The table itself is never modified by a purchase. */
USTRUCT(BlueprintType)
struct ASHFARM_API FTradeOffer : public FTradeItemConfig
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category="Trade")
    FText DisplayName;

    UPROPERTY(BlueprintReadOnly, Category="Trade")
    int32 RemainingStock = 0;

    UPROPERTY(BlueprintReadOnly, Category="Trade")
    int32 OwnedQuantity = 0;
};

UCLASS(BlueprintType, Config=Game)
class ASHFARM_API UTradeSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    void StartSeason(AFarmSeason* Season, AFarmLedger* Ledger, UAshFarmInventorySubsystem* Inventory);
    virtual void Deinitialize() override;
    virtual void OnWorldEndPlay(UWorld& InWorld) override;

    UFUNCTION(BlueprintPure, Category="Trade")
    TArray<FTradeOffer> GetOffers() const;

    UFUNCTION(BlueprintCallable, Category="Trade")
    bool Buy(FName ResourceId, int32 Quantity);

    UFUNCTION(BlueprintCallable, Category="Trade")
    bool Sell(FName ResourceId, int32 Quantity);

    UFUNCTION(BlueprintPure, Category="Trade")
    FString GetLastMessage() const { return LastMessage; }

    FSimpleMulticastDelegate Changed;

private:
    UPROPERTY(Config)
    TSoftObjectPtr<UDataTable> TradeTable;

    TWeakObjectPtr<AFarmSeason> Calendar;
    TWeakObjectPtr<AFarmLedger> Account;
    TWeakObjectPtr<UAshFarmInventorySubsystem> Stock;
    TArray<FTradeOffer> Offers;
    FString LastMessage;
    int32 StockDay = 0;
    bool bSettling = false;

    void Unbind();
    void Restock(int32 Day);
    bool Transact(FName ResourceId, int32 Quantity, bool bBuying);
    bool Reject(const TCHAR* Reason);
};
