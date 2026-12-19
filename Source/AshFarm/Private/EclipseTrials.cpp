#include "EclipseBasin.h"
#include "EclipseOracle.h"
#include "EclipseFoundry.h"
#include "AshFarmInventorySubsystem.h"
#include "FarmPlayerController.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

namespace EclipseCourts
{
    // Same local cm as Tools/Caldera/courts.py, converted to UE north/east/up.
    const FVector Center[]={{17800,9100,1170},{-12500,-14500,1960}};
    const FVector Console[]={Center[0]+FVector(-935,392,0),Center[1]+FVector(770,-394,0)};
    const FVector Sockets[]={{-384,-665,9},{-384,665,9},{768,0,9}};
    const TCHAR* const Sites[]={TEXT("观测宫"),TEXT("螺旋高炉")};
    const TCHAR* const Guardians[]={TEXT("窥星母鳐"),TEXT("熔脊铸王")};
    const TCHAR* const Spoils[]={TEXT("净水 × 2"),TEXT("木材 × 3")};
    constexpr float LensRadius=204.f;
    float FrontSpeed(int32 Health, bool bQuenched)
    {
        return (605.f-35.f*Health)*(bQuenched?.75f:1.f);
    }

    bool OnFloor(int32 I, const FVector& P)
    {
        const FVector Delta=P-Center[I];
        return Delta.Size2D() <= (I?1170.:1400.) && Delta.Z>=0 && Delta.Z<350;
    }

    bool NearConsole(int32 I, const FVector& P)
    {
        return OnFloor(I,P) && FVector::Dist2D(P,Console[I])<275 && P.Z-Console[I].Z<155;
    }

    void Animate(AActor* Boss, int32 Health, bool bWindUp, const FVector& At)
    {
        if (auto* Ray=Cast<AEclipseOracle>(Boss)) Ray->SetPhase(Health,bWindUp,At);
        if (auto* Crab=Cast<AEclipseFoundry>(Boss)) Crab->SetPhase(Health,bWindUp,At);
    }
}

EEclipsePhase AEclipseBasin::GetTrialPhase(int32 Index) const
{
    return Index>=0 && Index<2 ? Courts[Index].Stage : EEclipsePhase::Dormant;
}

int32 AEclipseBasin::GetTrialSeals(int32 Index) const
{
    return Index>=0 && Index<2 ? Courts[Index].Health : 0;
}

int32 AEclipseBasin::GetTrialIntegrity(int32 Index) const
{
    return Index>=0 && Index<2 ? Courts[Index].Shield : 0;
}

FVector AEclipseBasin::GetTrialTarget(int32 Index) const
{
    using namespace EclipseCourts;
    if (Index==0) return Origin+Center[0]+Sockets[FMath::Clamp(3-Courts[0].Health,0,2)];
    return Index==1 ? Origin+Center[1] : FVector::ZeroVector;
}

float AEclipseBasin::GetWaveRadius() const
{
    return Courts[1].Wave;
}

void AEclipseBasin::InstallTrials()
{
    using namespace EclipseCourts;
    for (int32 I=0; I<2; ++I)
    {
        auto& Trial=Courts[I];
        Part(I?TEXT("CourtForge"):TEXT("CourtLens"),FVector::ZeroVector);
        Part(TEXT("Votive"),Console[I],true,false,I?0.f:180.f);
        Trial.Beacon=Lamp(Console[I]+FVector(0,0,174),I?FLinearColor(1,.22f,.04f):FLinearColor(.07f,.8f,1),580,4200);
        Trial.Marker=Part(I?TEXT("Pulse"):TEXT("Ward"),Center[I]+FVector(0,0,10),false,true);
        Trial.Marker->SetVisibility(false);
    }
}

bool AEclipseBasin::UseTrial(const FVector& P)
{
    using namespace EclipseCourts;
    for (int32 I=0; I<2; ++I)
    {
        auto& Trial=Courts[I];
        if (Trial.Active())
        {
            if (I && Trial.Stage==EEclipsePhase::Exposed && Trial.Boss.IsValid() && OnFloor(I,P))
                ResolveTrial(I,true);
            return true;
        }
        if (!NearConsole(I,P)) continue;
        if (Trial.Stage==EEclipsePhase::Claimed)
            Note(I?TEXT("锻炉停机了。炉灰下露出一枚运种车的徽章。"):TEXT("旧观测记录   /   最先变暗的是城市南面的天空。"));
        else if (Trial.Stage==EEclipsePhase::Cleansed)
        {
            auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
            const int32 Count=I?3:2;
            const FName Resource(I?TEXT("Wood"):TEXT("Water"));
            if (Stock && Stock->HasResource(Resource) && Stock->GetFreeCapacity()>=Count)
            {
                Trial.Stage=EEclipsePhase::Claimed;
                Stock->AddResource(Resource,Count);
                Note(FString::Printf(TEXT("%s 已入库   /   本季已领取"),Spoils[I]));
            }
            else Note(FString::Printf(TEXT("需要 %d 格仓容   /   奖励已保留"),Count));
        }
        else
        {
            if (I) Trial.Boss=GetWorld()->SpawnActor<AEclipseFoundry>(Origin+Center[I],FRotator::ZeroRotator);
            else Trial.Boss=GetWorld()->SpawnActor<AEclipseOracle>(Origin+Center[I],FRotator(0,180,0));
            if (!Trial.Boss.IsValid()) return false;
            Trial.Stage=EEclipsePhase::Tracking;
            Trial.Timer=2.6f;
            Trial.Health=Trial.Shield=3;
            Remaining=0;
        }
        NextReadout=0;
        return true;
    }
    return false;
}

bool AEclipseBasin::TrialShot(AActor* HitActor, const FVector& P)
{
    using namespace EclipseCourts;
    for (int32 I=0; I<2; ++I)
    {
        const auto& Trial=Courts[I];
        if (!Trial.Boss.IsValid() || HitActor!=Trial.Boss.Get() || !OnFloor(I,P)) continue;
        if (I ? Trial.Stage!=EEclipsePhase::Exposed :
            (Trial.Stage!=EEclipsePhase::Charging || FVector::Dist2D(Origin+P,GetTrialTarget(I))>LensRadius)) return false;
        ResolveTrial(I,true);
        return true;
    }
    return false;
}

void AEclipseBasin::ResolveTrial(int32 I, bool Success)
{
    using namespace EclipseCourts;
    auto& Trial=Courts[I];
    Trial.Marker->SetVisibility(false);
    Trial.Wave=0;
    Trial.Timer=1.8f;
    Trial.Stage=EEclipsePhase::Tracking;
    if (Success) --Trial.Health;
    else --Trial.Shield;
    Animate(Trial.Boss.Get(),Trial.Health,false,Origin+Center[I]);
    if (!Trial.Health)
    {
        Trial.Stage=EEclipsePhase::Cleansed;
        Trial.Boss.Reset();
        Trial.Beacon->SetLightColor(FLinearColor(.12f,1,.45f));
        Isolated[I+1]=true;
        Note(FString::Printf(TEXT("%s已沉寂   /   回到发绿光的祭台领奖"),Guardians[I]));
    }
    else Note(Success?TEXT("击破一层封印"):I?TEXT("被热浪击中   /   橙环靠近时起跳"):TEXT("光束灼伤   /   留在青色圆盘内"),1.55f);
    NextReadout=0;
}

void AEclipseBasin::UpdateTrials(AFarmPlayerController* PC, const FVector& P, float Dt)
{
    using namespace EclipseCourts;
    for (int32 I=0; I<2; ++I)
    {
        auto& Trial=Courts[I];
        if (!Trial.Active()) continue;
        if (!Trial.Shield || !Trial.Boss.IsValid() || !OnFloor(I,P) || !PC->Exploring()
            || PC->IsJetpackActive() || PC->IsDriving())
        {
            Note(Trial.Shield?TEXT("已离开战场   /   可从祭台重新挑战"):TEXT("护盾耗尽   /   回祭台重试"),3);
            if (Trial.Boss.IsValid()) Trial.Boss->Destroy();
            Trial.Boss.Reset();
            Trial.Stage=EEclipsePhase::Dormant;
            Trial.Health=Trial.Shield=3;
            Trial.Wave=0;
            Trial.Marker->SetVisibility(false);
            continue;
        }
        Trial.Timer-=Dt;
        if (Trial.Timer>0) continue;
        if (Trial.Stage==EEclipsePhase::Tracking)
        {
            Trial.Stage=EEclipsePhase::Charging;
            Trial.Timer=I?1.8f:4.5f+.35f*Trial.Health+(Enabled[2]?2.f:0.f);
            Animate(Trial.Boss.Get(),Trial.Health,true,I?Origin+P:GetTrialTarget(I));
            if (!I)
            {
                Trial.Marker->SetRelativeLocation(GetTrialTarget(0)-Origin);
                Trial.Marker->SetRelativeScale3D(FVector(LensRadius/125.,LensRadius/125.,1));
                Trial.Marker->SetVisibility(true);
            }
        }
        else if (!I)
        {
            ResolveTrial(0,FVector::Dist2D(Origin+P,GetTrialTarget(0))<=LensRadius);
        }
        else if (Trial.Stage==EEclipsePhase::Exposed)
        {
            Trial.Stage=EEclipsePhase::Tracking;
            Trial.Timer=1.8f;
            Note(TEXT("炉心已闭合   /   等待下一次捶地"),1.4f);
        }
        else
        {
            // Sweep the wavefront once per strike, even if a slow frame skipped over the player.
            if (Trial.Wave==0)
            {
                Animate(Trial.Boss.Get(),Trial.Health,false,Origin+P);
                Trial.Marker->SetVisibility(true);
            }
            Trial.Wave=225.f-Trial.Timer*FrontSpeed(Trial.Health,Enabled[4]);
            Trial.Marker->SetRelativeScale3D(FVector(Trial.Wave/260.,Trial.Wave/260.,1));
            if (Trial.Wave<FVector::Dist2D(P,Center[1])) continue;
            if (P.Z-Center[1].Z<133.) ResolveTrial(1,false);
            else
            {
                Trial.Wave=0;
                Trial.Marker->SetVisibility(false);
                Trial.Stage=EEclipsePhase::Exposed;
                Trial.Timer=6;
            }
        }
    }
}

bool AEclipseBasin::DescribeTrial(AFarmPlayerController* PC, const FVector& P)
{
    using namespace EclipseCourts;
    for (int32 I=0; I<2; ++I)
    {
        const auto& Trial=Courts[I];
        if (FVector::Dist2D(P,Center[I])>2350 || FMath::Abs(P.Z-Center[I].Z)>2300) continue;
        Display=FString::Printf(TEXT("旧盆地    /    %s      污染 %d%%\n%s"),Sites[I],GetPollution(),Guardians[I]);
        if (Trial.Active())
        {
            Display+=FString::Printf(TEXT("    封印 %d / 3     护盾 %d / 3\n"),Trial.Health,Trial.Shield);
            if (Trial.Stage==EEclipsePhase::Tracking)
                Display+=I?TEXT("远离炉心   /   橙环靠近时按空格跳跃"):TEXT("等待观测盘亮起   /   进入青圈反射星光");
            else if (!I)
            {
                const double D=FVector::Dist2D(Origin+P,GetTrialTarget(0));
                const TCHAR* const Compass[]={TEXT("西南"),TEXT("东南"),TEXT("正北")};
                Display+=FString::Printf(TEXT("%.1f 秒   "),Trial.Timer);
                Display+=D<=LensRadius?TEXT("保持在青圈内   /   自动反射"):
                    FString::Printf(TEXT("进入%s观测盘    %.1f m"),Compass[3-Trial.Health],D*.01);
            }
            else if (Trial.Stage==EEclipsePhase::Exposed)
                Display+=FString::Printf(TEXT("%.1f 秒    E    反击炉心"),Trial.Timer);
            else if (Trial.Wave==0)
                Display+=FString::Printf(TEXT("举螯蓄力   %.1f 秒    /    拉开距离"),Trial.Timer);
            else
                Display+=(FVector::Dist2D(P,Center[I])-Trial.Wave)/FrontSpeed(Trial.Health,Enabled[4])<.43
                    ?TEXT("空格    现在跳！"):TEXT("热浪逼近   /   准备跳跃");
        }
        else if (PC->IsDriving() || PC->IsJetpackActive()) Display+=TEXT("\n步行接近祭台");
        else if (!NearConsole(I,P))
            Display+=FString::Printf(TEXT("\n沿坡道登台    /    %s侧祭台    %.0f m"),I?TEXT("北"):TEXT("南"),FVector::Dist2D(P,Console[I])*.01);
        else if (Trial.Stage==EEclipsePhase::Cleansed)
            Display+=FString::Printf(TEXT("\nE    领取%s"),Spoils[I]);
        else Display+=Trial.Stage==EEclipsePhase::Claimed?TEXT("    已击败\nE    查看遗迹"):TEXT("\nE    唤醒首领   /   离开圆台可重试");
        return true;
    }
    return false;
}
