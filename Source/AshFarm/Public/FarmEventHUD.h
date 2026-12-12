#pragma once

#include "CoreMinimal.h"
#include "FarmEventSubsystem.h"
#include "GameFramework/HUD.h"
#include "FarmEventHUD.generated.h"

class AHandPump;

/** A minimal event-driven readout for the local farm viewport. */
UCLASS()
class ASHFARM_API AFarmEventHUD : public AHUD
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "Farm|Hints")
    void OpenHints();

    UFUNCTION(BlueprintCallable, Category = "Farm|Hints")
    void CloseHints();

    UFUNCTION(BlueprintPure, Category = "Farm|Hints")
    bool AreHintsOpen() const { return bHintsOpen; }

    UFUNCTION(BlueprintPure, Category = "Farm|Hints")
    FString GetWaterText() const { return WaterText; }

    UFUNCTION(BlueprintPure, Category = "Farm|Hints")
    FString GetMaturityText() const { return MaturityText; }

    UFUNCTION(BlueprintPure, Category = "Farm|Hints")
    int32 GetEventCount() const { return EventCount; }

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void DrawHUD() override;

private:
    bool bHintsOpen = false;
    int32 EventCount = 0;
    FString WaterText;
    FString MaturityText;
    TWeakObjectPtr<UFarmEventChannel> MatureChannel;
    TWeakObjectPtr<UFarmEventChannel> WaterChannel;
    TMap<TWeakObjectPtr<AHandPump>, double> WaterByPump;
    FTimerHandle InitialSnapshotTimer;
    FTimerHandle MaturityTimer;

    void ReadSnapshot();
    void TrackPump(AHandPump* Pump, double Water);
    void FormatWaterText();
    void ShowMaturityText(FString Text);
    void ClearMaturityText();

    UFUNCTION()
    void OnMature(const FFarmEvent& Event);

    UFUNCTION()
    void OnWaterChanged(const FFarmEvent& Event);

    UFUNCTION()
    void OnPumpDestroyed(AActor* Actor);
};
