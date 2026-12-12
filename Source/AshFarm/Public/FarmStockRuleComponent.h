#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FarmEventSubsystem.h"
#include "FarmStockRuleComponent.generated.h"

/** One deferred low-stock reminder per resource in the current farm. */
UCLASS(ClassGroup = Farm)
class ASHFARM_API UFarmStockRuleComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    int32 GetEventCount() const { return EventCount; }
    int32 GetReminderCount() const { return ReminderCount; }

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    int32 EventCount = 0;
    int32 ReminderCount = 0;
    TWeakObjectPtr<UFarmEventChannel> LowChannel;
    TWeakObjectPtr<UFarmEventChannel> StockChannel;
    TMap<FName, FTimerHandle> Pending;

    UFUNCTION()
    void OnStockLow(const FFarmEvent& Event);

    UFUNCTION()
    void OnStockChanged(const FFarmEvent& Event);

    void DeliverReminder(FName ResourceId);
};
