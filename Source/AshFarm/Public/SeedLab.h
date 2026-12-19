#pragma once

#include "CoreMinimal.h"
#include "FarmInteractable.h"
#include "GameFramework/Actor.h"
#include "SeedLab.generated.h"

struct FRecoveryCrop
{
    FName Row;
    const TCHAR* Name;
    const TCHAR* Site;
    FVector Location;
    FName Seed() const { return FName(*(TEXT("Seed_")+Row.ToString())); }
};

enum class ERecoveryStage : uint8 { Field, Carried, Submitted, Archived };

UCLASS()
class ASHFARM_API ASeedLab : public AActor, public IFarmInteractable
{
    GENERATED_BODY()
public:
    ASeedLab();
    static void Install(UWorld* World,bool bEstate=false);
    static const FRecoveryCrop Crops[3];
    static bool IsRecoveredSeed(FName Id);
    static bool Unlocked(UWorld* World,FName Row);
    bool CanUse(const APlayerController* PC) const;
    FString Act(APlayerController* PC,FName Action);
    FName ActionFor(int32 Index) const;
    ERecoveryStage Stage(int32 Index) const { return Lab->Progress[Index]; }
    int32 SiteIndex = INDEX_NONE;
    bool bHatch = false;
    UFUNCTION(BlueprintPure, Category="SeedLab")
    int32 GetRecoveryStage(int32 Index) const;

    virtual void OnFarmSelected_Implementation(APlayerController*) override {}
    virtual void OnFarmDeselected_Implementation(APlayerController*) override {}
    virtual void OnFarmInteracted_Implementation(APlayerController*) override {}
private:
    UPROPERTY()
    TObjectPtr<ASeedLab> Lab;
    ERecoveryStage Progress[3] = {};
    TWeakObjectPtr<AActor> Display[3];
    TWeakObjectPtr<AActor> Samples[3];
    TWeakObjectPtr<AActor> Markers[3];
    bool bBusy = false;
    void Furnish();
    void BuildStation();
};
