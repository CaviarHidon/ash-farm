#pragma once
#include "CoreMinimal.h"
#include "CommonActivatableWidget.h"
#include "FarmEventSubsystem.h"
#include "FarmTerminal.generated.h"

UCLASS()
class ASHFARM_API UFarmTerminal : public UCommonActivatableWidget
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Greyline")
    void Command(FName Action);

    UFUNCTION(BlueprintCallable, Category="Greyline")
    void SetTradeOffers(const TArray<FText>& Offers);

    UFUNCTION(BlueprintCallable, Category="Greyline")
    void Notify(const FString& Message);

    UFUNCTION(BlueprintPure, Category="Greyline")
    FName GetPage() const { return Page; }

    bool Modal() const { return !Page.IsNone() && Page != "Inspect"; }
    void SelectionChanged();
    void Refresh();
    virtual void NativeConstruct() override;
    virtual void NativeDestruct() override;
    virtual FReply NativeOnPreviewKeyDown(const FGeometry&, const FKeyEvent&) override;
private:
    UPROPERTY(meta=(BindWidget))
    TObjectPtr<class UNativeWidgetHost> ConsoleSurface;
    UFUNCTION()
    void OnChange(const FFarmEvent& E);
    UFUNCTION()
    void Lost(AActor* Actor);
    void Bind(bool bEnable);
    void Show(FName NewPage);
    void ObserveAnimal(class ABasinAnimal* Animal,bool bClan);
    void RefreshFromEvent();
    void SyncSeason();
    void SyncTrade();
    void RepairFacility(AActor* Facility);
    void ClearMessage();
    int32 LotSize=1;
    FName Page, Filter;
    FString Message;
    TArray<FText> Listings;
    TWeakObjectPtr<AActor> Target;
    FTimerHandle Dismiss,Watch,DeferredRefresh;
    TWeakObjectPtr<class ABasinAnimal> Observed;
    FName WildlifeTab="FieldLand";
    int32 SelectedClan=INDEX_NONE;
    FString FieldNote;
    TSharedPtr<class SOverlay> Surface;
};
