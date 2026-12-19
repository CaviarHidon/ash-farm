#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EclipseBasin.generated.h"

class AFarmPlayerController;
class AEclipseWarden;
class UStaticMeshComponent;
class UPointLightComponent;

UENUM(BlueprintType)
enum class EEclipsePhase : uint8
{
    Dormant, Tracking, Charging, Exposed, Cleansed, Claimed
};

/** Main's pollution source. Each season owns its own relays, boss and unclaimed loot. */
UCLASS(Transient, NotBlueprintable)
class ASHFARM_API AEclipseBasin : public AActor
{
    GENERATED_BODY()

public:
    AEclipseBasin();
    static const FVector Origin;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    bool Interact(AFarmPlayerController* Player);
    bool CanUsePointer(const AFarmPlayerController* Player, bool Secondary) const;
    const FString& Readout() const { return Display; }

    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    EEclipsePhase GetPhase() const { return Phase; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetSeals() const { return Seals; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetIntegrity() const { return Integrity; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetRelays() const { return Powered[0] + Powered[1]; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetRecords() const { return Read[0] + Read[1]; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetIsolatedNests() const { return Isolated[0] + Isolated[1] + Isolated[2]; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetPollution() const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    FVector GetCounterPoint() const;
    // 0 is the observatory, 1 the foundry. Both are optional and independent of the main seal.
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    EEclipsePhase GetTrialPhase(int32 Index) const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetTrialSeals(int32 Index) const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetTrialIntegrity(int32 Index) const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    FVector GetTrialTarget(int32 Index) const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    float GetWaveRadius() const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    bool IsStationActive(int32 Index) const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetWatchCount() const;
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetThreatRoute() const { return Incoming; }
    UFUNCTION(BlueprintPure, Category="Farm|Caldera")
    int32 GetRepelled() const { return Repelled; }
    static bool StationView(int32 Index, FVector& At, FRotator& View);
    /** A confirmed weapon hit can consume the same exposed seal as the floor ward. */
    UFUNCTION(BlueprintCallable, Category="Farm|Caldera")
    bool TryWeaponHit(AActor* HitActor, APawn* Shooter);

private:
    enum class ESite : uint8 { WestDoor, EastDoor, Water, Flux, Altar, WestLog, EastLog, NorthNest, EastNest, SouthNest, None };
    UStaticMeshComponent* Part(const TCHAR* Name, FVector Offset, bool Solid=true, bool Moving=false, float Yaw=90.f);
    UPointLightComponent* Lamp(FVector Offset, FLinearColor Tint, float Radius, float Power);
    ESite Nearest(const AFarmPlayerController* Player) const;
    FString Prompt(ESite Site) const;
    void UpdateDisplay(AFarmPlayerController* Player, const FVector& P);
    void Note(FString Text, float Seconds=5.f);
    bool Fighting() const;
    void StrikePlayer(float Damage);
    void StartFight();
    void UpdateFight(const FVector& P, float Dt);
    void ResetFight(bool Defeat);
    void Counter();
    void Collect();
    void MoveRelays(const FVector& P, float Dt);
    void InstallTide();
    void UpdateTide(float Dt);
    struct FCourt
    {
        TWeakObjectPtr<AActor> Boss;
        UStaticMeshComponent* Marker = nullptr;
        UPointLightComponent* Beacon = nullptr;
        EEclipsePhase Stage = EEclipsePhase::Dormant;
        int32 Health = 3;
        int32 Shield = 3;
        float Timer = 0;
        float Wave = 0;
        bool Active() const
        {
            return Stage==EEclipsePhase::Tracking || Stage==EEclipsePhase::Charging || Stage==EEclipsePhase::Exposed;
        }
    };
    FCourt Courts[2];
    void InstallTrials();
    bool UseTrial(const FVector& P);
    bool TrialShot(AActor* HitActor, const FVector& P);
    void UpdateTrials(AFarmPlayerController* PC, const FVector& P, float Dt);
    void ResolveTrial(int32 I, bool Success);
    bool DescribeTrial(AFarmPlayerController* PC, const FVector& P);
    struct FPatrol
    {
        TWeakObjectPtr<class AEclipseSentry> Sentinel;
        double NextPose = 0;
        double Returns = 0;
        float Period = 0;
        FVector Midpoint = FVector::ZeroVector;
        float Extent = 0;
    };
    void InstallTerritories();
    void AdvancePatrols(AFarmPlayerController* PC, const FVector& P, float Dt);
    bool UseStation(const FVector& P);
    int32 NearbyStation(const FVector& P) const;
    void TerritoryHint(AFarmPlayerController* PC, const FVector& P);
    void Repel(int32 Index);
    void ClearAttack();
    bool SentryShot(AActor* HitActor, const FVector& P);
    FPatrol Patrols[6];
    bool Enabled[6]{};
    UStaticMeshComponent* Meters[6]{};
    UStaticMeshComponent* Switches[6]{};
    UPointLightComponent* Signals[6]{};
    UStaticMeshComponent* ImpactRing = nullptr;
    UPROPERTY(Transient)
    TArray<UStaticMesh*> ResidentMeshes;
    TSharedPtr<struct FStreamableHandle> GuardianCache;
    double LastAlert = -10;
    double TravelClock = 0;
    double StaggerEnd = 0;
    int32 Incoming = INDEX_NONE;
    int32 Repelled = 0;
    FVector Lock = FVector::ZeroVector;

    // Components belong to this actor for its entire lifetime. All spatial data is relative to Origin.
    UStaticMeshComponent* Door[2]{};
    UStaticMeshComponent* Wheel[2]{};
    UPointLightComponent* Lights[2]{};
    UStaticMeshComponent* Stars = nullptr;
    UStaticMeshComponent* Danger = nullptr;
    UStaticMeshComponent* Ward = nullptr;
    UPointLightComponent* Heart = nullptr;
    TWeakObjectPtr<AEclipseWarden> Warden;
    TWeakObjectPtr<class AEclipseFlock> Flock;
    UStaticMeshComponent* Husk[3]{};
    UStaticMeshComponent* Seed[3]{};
    UStaticMeshComponent* Region[3]{};
    UStaticMeshComponent* Veins[3]{};
    UPointLightComponent* NestLights[3]{};
    bool Isolated[3]{};
    float Bloom[3]{1.f,1.f,1.f};
    int32 PreviousPollution = -1;
    EEclipsePhase Phase = EEclipsePhase::Dormant;
    bool Open[2]{};
    bool Powered[2]{};
    bool Read[2]{};
    float Lift[2]{};
    float Turns[2]{};
    int32 Integrity = 3;
    int32 Seals = 3;
    FVector Target = FVector::ZeroVector;
    float Clock = 0;
    float Spin = 0;
    float Remaining = 0;
    float NextReadout = 0;
    FString Display;
    FString Message;
};
