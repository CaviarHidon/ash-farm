#include "FarmSeason.h"
#include "BasinAnimal.h"
#include "FarmGameMode.h"
#include "AshFarmInventorySubsystem.h"
#include "FarmDisaster.h"
#include "TradeStation.h"
#include "TradeSubsystem.h"
#include "EngineUtils.h"
#include "Engine/DirectionalLight.h"
#include "Components/DirectionalLightComponent.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"

bool AFarmLedger::PostBalanceDelta(int32 Delta)
{
    const int64 Next = static_cast<int64>(Balance) + Delta;
    if (!Delta || Next < 0 || Next > MAX_int32) return false;
    Balance = static_cast<int32>(Next);
    return true;
}

bool AFarmLedger::TrySpend(int32 Cost)
{
    if (Cost<=0 || !PostBalanceDelta(-Cost)) return false;
    Changed.Broadcast();
    return true;
}

bool AFarmLedger::AddFunds(int32 Amount)
{
    if (Amount<=0 || !PostBalanceDelta(Amount)) return false;
    Changed.Broadcast();
    return true;
}

void AFarmGameMode::StartPlay()
{
    auto* Session=Cast<UGreylineInstance>(GetGameInstance());
    auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
    if (Stock && Session && Session->bPlayed) Stock->ResetSeason();
    if (Session) Session->bPlayed=true;
    Deadline=FMath::Clamp(Deadline,1,365);
    Difficulty=FMath::Clamp(Difficulty,1,3);
    TargetProduce=FMath::Clamp(TargetProduce,1,10000)+2*(Difficulty-1);
    TargetFacilities=FMath::Clamp(TargetFacilities,0,50);
    DaySeconds=FMath::Clamp(DaySeconds,1.f,86400.f);
    Super::StartPlay();
    auto* PC=GetWorld()->GetFirstPlayerController();
    auto* Account=PC ? PC->GetPlayerState<AFarmLedger>() : nullptr;
    if (Account) Account->AddFunds(StartingCredits);
    ATradeStation::InstallAtWarehouse(GetWorld());
    if (UGameplayStatics::GetCurrentLevelName(this,true) == TEXT("Main"))
        ABasinAnimal::Populate(GetWorld());
    if (auto* Market=GetWorld()->GetSubsystem<UTradeSubsystem>())
        Market->StartSeason(GetGameState<AFarmSeason>(),Account,Stock);
    if (auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>())
    {
        Hazards->Changed.AddUObject(this,&AFarmGameMode::Lighting);
        Hazards->StartSeason();
    }
    for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
    {
        auto* Light=It->FindComponentByClass<UDirectionalLightComponent>();
        if (!Light || Light->Mobility==EComponentMobility::Static) continue;
        Sun=Light;
        DayIntensity=Light->Intensity;
        DayColor=Light->GetLightColor();
        break;
    }
    Lighting();
    Speed(Session ? Session->PreferredSpeed : 1);
}

void AFarmGameMode::Lighting()
{
    const auto* S=GetGameState<AFarmSeason>();
    if (!Sun.IsValid() || !S) return;
    float Daylight=FMath::Clamp(0.5f+1.5f*FMath::Sin((S->Minute-360)*PI/720.f),0.f,1.f);
    const FLinearColor Night(0.31f,0.5f,0.9f);
    const FLinearColor Twilight(1.f,0.59f,0.33f);
    const auto Color=Daylight<0.5f ? FMath::Lerp(Night,Twilight,2*Daylight) :
        FMath::Lerp(Twilight,DayColor,2*Daylight-1);
    // Layer a temporary cast over today's lighting. Ending an event uses the
    // current hour and weather, including when it crossed midnight.
    const auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    const FName Active=Hazards ? Hazards->GetActiveType() : NAME_None;
    FLinearColor Tint=FLinearColor::White;
    if (Active=="AcidRain") Tint=FLinearColor(0.62f,1.f,0.75f);
    else if (Active=="Sandstorm") Tint=FLinearColor(1.f,0.62f,0.36f);
    else if (Active=="Radiation") Tint=FLinearColor(0.81f,0.58f,1.f);
    Sun->SetLightColor(Color*Tint);
    Sun->SetIntensity(DayIntensity*(0.24f+0.76f*Daylight)*(S->Weather==TEXT("晴朗")?1.f:0.8f)
                      *(Active.IsNone()?1.f:0.72f));
}

void AFarmGameMode::Speed(int32 N)
{
    auto* S=GetGameState<AFarmSeason>();
    if (!S || !S->Result.IsNone() || (N!=0 && N!=1 && N!=2 && N!=4)) return;
    UGameplayStatics::SetGamePaused(this,N==0);
    if (N)
    {
        UGameplayStatics::SetGlobalTimeDilation(this,N);
        if (auto* Session=Cast<UGreylineInstance>(GetGameInstance())) Session->PreferredSpeed=N;
    }
    Rate=N;
    S->Changed.Broadcast();
}

void AFarmGameMode::Tick(float Delta)
{
    Super::Tick(Delta);
    auto* S=GetGameState<AFarmSeason>();
    if (!S || Rate==0 || !S->Result.IsNone() || Delta<=0) return;
    Remainder+=Delta*1440.0/DaySeconds;
    if (Remainder<1) return;
    const int32 Step=FMath::FloorToInt(Remainder);
    Remainder-=Step;
    auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    // Fast-forward can cross both a trigger and its expiry within one frame.
    for (int32 I=0; I<Step && S->Result.IsNone() && Rate>0; ++I)
    {
        if (++S->Minute>=1440)
        {
            S->Minute=0;
            ++S->Day;
            if (S->Day>Deadline) break;
            S->Weather=S->Day%3==1?TEXT("晴朗"):S->Day%3==2?TEXT("多云"):TEXT("阴天");
            S->DayChanged.Broadcast(S->Day);
        }
        if (Hazards) Hazards->AdvanceMinute(S->Day,S->Minute);
    }
    Lighting();
    Evaluate();
}

void AFarmGameMode::Record(int32 Yield,int32 Builds,int32 Jobs)
{
    auto* S=GetGameState<AFarmSeason>();
    if (!S) return;
    // A harvest/build can settle the season inside the worker's final transaction.
    if (!S->Result.IsNone() && Jobs==1 && Yield==0 && Builds==0)
    {
        ++S->Jobs;
        S->Score+=5;
        if (auto* Session=Cast<UGreylineInstance>(GetGameInstance())) Session->PreviousScore=S->Score;
        S->Changed.Broadcast();
        return;
    }
    if (Rate==0 || !S->Result.IsNone()) return;
    S->Harvested+=Yield;
    S->Facilities+=Builds;
    S->Jobs+=Jobs;
    if (Yield>0)
        if (auto* PC=GetWorld()->GetFirstPlayerController())
            if (auto* Account=PC->GetPlayerState<AFarmLedger>()) ++Account->Deliveries;
    Evaluate();
}

void AFarmGameMode::Evaluate()
{
    auto* S=GetGameState<AFarmSeason>();
    if (!S || !S->Result.IsNone()) return;
    S->Score=10*S->Harvested+50*S->Facilities+5*S->Jobs;
    if (S->Day>Deadline) S->Result="Expired";
    else if (S->Harvested>=TargetProduce && S->Facilities>=TargetFacilities) S->Result="Recovered";
    if (!S->Result.IsNone())
    {
        Rate=0;
        if (auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>()) Hazards->EndDisaster();
        if (auto* Session=Cast<UGreylineInstance>(GetGameInstance())) Session->PreviousScore=S->Score;
        UGameplayStatics::SetGamePaused(this,true);
    }
    S->Changed.Broadcast();
}

void AFarmGameMode::RestartSeason()
{
    UGameplayStatics::SetGamePaused(this,false);
    UGameplayStatics::SetGlobalTimeDilation(this,1.f);
    UGameplayStatics::OpenLevel(this,FName(*UGameplayStatics::GetCurrentLevelName(this,true)));
}
