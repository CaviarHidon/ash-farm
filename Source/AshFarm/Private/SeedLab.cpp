#include "SeedLab.h"
#include "AshFarmInventorySubsystem.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Components/SceneComponent.h"

const FRecoveryCrop ASeedLab::Crops[3] = {
    {"Potato",TEXT("土豆"),TEXT("A   南侧蓄水罐旁"),{-7500,2310,0}},
    {"Corn",TEXT("玉米"),TEXT("B   北门货棚前"),{4230,-750,0}},
    {"Beet",TEXT("红甜菜"),TEXT("C   东北高架坡道下"),{4300,4520,0}}
};

ASeedLab::ASeedLab()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Station")));
    Lab=this;
}

bool ASeedLab::IsRecoveredSeed(FName Id)
{
    for (const auto& Crop:Crops) if (Crop.Seed()==Id) return true;
    return false;
}

bool ASeedLab::Unlocked(UWorld* World,FName Row)
{
    for (int32 I=0;I<3;++I)
        if (Crops[I].Row==Row)
        {
            for (TActorIterator<ASeedLab> It(World);It;++It)
                return It->Stage(I)==ERecoveryStage::Archived;
            return false;
        }
    return false;
}

int32 ASeedLab::GetRecoveryStage(int32 Index) const
{
    return Index>=0 && Index<3 ? int32(Stage(Index)) : INDEX_NONE;
}

bool ASeedLab::CanUse(const APlayerController* PC) const
{
    const APawn* Pawn=PC?PC->GetPawn():nullptr;
    return Pawn && Pawn->GetWorld()==GetWorld() &&
        FVector::DistSquared(Pawn->GetActorLocation(),GetActorLocation())<=FMath::Square(380.);
}

FName ASeedLab::ActionFor(int32 I) const
{
    const auto State=Stage(I);
    if (SiteIndex!=INDEX_NONE)
        return SiteIndex==I && State==ERecoveryStage::Field ? FName("RecoverSample") : FName();
    const auto Row=Crops[I].Row.ToString();
    if (State==ERecoveryStage::Carried) return FName(*(TEXT("Deposit_")+Row));
    if (bHatch) return NAME_None;
    if (State==ERecoveryStage::Submitted) return FName(*(TEXT("Identify_")+Row));
    if (State==ERecoveryStage::Archived) return FName(*(TEXT("Reserve_")+Row));
    return NAME_None;
}

FString ASeedLab::Act(APlayerController* PC,FName Action)
{
    if (!CanUse(PC)) return TEXT("请走近设备");
    if (Lab->bBusy || Action.IsNone()) return TEXT("操作不可用");
    TGuardValue<bool> Lock(Lab->bBusy,true);
    for (int32 I=0;I<3;++I)
    {
        if (Action!=ActionFor(I)) continue;
        auto& State=Lab->Progress[I];
        if (State==ERecoveryStage::Field)
        {
            State=ERecoveryStage::Carried;
            if (Lab->Markers[I].IsValid()) Lab->Markers[I]->SetActorHiddenInGame(true);
            return TEXT("样本已装袋，送至农田南侧研究室");
        }
        if (State==ERecoveryStage::Carried)
        {
            State=ERecoveryStage::Submitted;
            if (Lab->Samples[I].IsValid()) Lab->Samples[I]->SetActorHiddenInGame(false);
            return TEXT("已登记，请在室内鉴定台完成研究");
        }
        auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
        const FName Seed=Crops[I].Seed();
        if (!Stock || !Stock->HasCategory(Seed,"Seed")) return TEXT("种子目录不可用");
        const bool First=State==ERecoveryStage::Submitted;
        if (!First && Stock->GetQuantity(Seed)>0) return TEXT("库存用完后可领取保种苗");
        const int32 Count=First?3:1;
        if (Stock->GetFreeCapacity()<Count) return TEXT("仓库空间不足，样本已保留");
        if (Stock->AddResource(Seed,Count)!=Count) return TEXT("入库失败");
        State=ERecoveryStage::Archived;
        if (Lab->Samples[I].IsValid()) Lab->Samples[I]->SetActorHiddenInGame(true);
        if (Lab->Display[I].IsValid()) Lab->Display[I]->SetActorHiddenInGame(false);
        return FString::Printf(TEXT("%s种子 +%d    /    可在种植床播种"),Crops[I].Name,Count);
    }
    return TEXT("状态已变化，请查看档案");
}

void ASeedLab::Install(UWorld* World,bool bEstate)
{
    auto* Desk=World->SpawnActor<ASeedLab>(bEstate?FVector(-7650,2775,13):FVector(-3100,985,-22),FRotator::ZeroRotator);
    Desk->Lab=Desk;
    Desk->Furnish();
    Desk->BuildStation();
    auto* Hatch=World->SpawnActor<ASeedLab>(bEstate?FVector(-7230,2220,13):FVector(-2680,430,-22),FRotator::ZeroRotator);
    Hatch->Lab=Desk;
    Hatch->bHatch=true;
    Hatch->BuildStation();
    for (int32 I=0;I<3;++I)
    {
        FVector P=Crops[I].Location;
        if (bEstate && I==0) P=FVector(-7600,-2400,0);
        if (bEstate && I==1) P=FVector(4490,270,0);
        FHitResult Hit;
        if (World->LineTraceSingleByChannel(Hit,P+FVector(0,0,125),P-FVector(0,0,500),ECC_Visibility))
            P.Z=Hit.ImpactPoint.Z;
        auto* Site=World->SpawnActor<ASeedLab>(P,FRotator::ZeroRotator);
        Site->Lab=Desk;
        Site->SiteIndex=I;
        Site->BuildStation();
    }
}
