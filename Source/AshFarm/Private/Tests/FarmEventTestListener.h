#pragma once

#include "FarmEventSubsystem.h"
#include "FarmEventTestListener.generated.h"

UCLASS(Transient)
class UFarmEventTestListener : public UObject
{
    GENERATED_BODY()
public:
    TArray<FFarmEvent> Received;

    UFUNCTION()
    void Record(const FFarmEvent& Event) { Received.Add(Event); }
};
