#pragma once

#include "FarmEventSubsystem.h"
#include "FarmEventTestListener.generated.h"

UCLASS(Transient)
class UFarmEventTestListener : public UObject
{
    GENERATED_BODY()
public:
    TArray<FFarmEvent> Received;
    TFunction<void(const FFarmEvent&)> AfterRecord;

    UFUNCTION()
    void Record(const FFarmEvent& Event)
    {
        Received.Add(Event);
        if (AfterRecord) AfterRecord(Event);
    }
};
