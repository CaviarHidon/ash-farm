#include "FarmTerminal.h"
#include "EclipseBasin.h"
#include "SeedLab.h"
#include "GreylineConsole.h"
#include "BasinAnimal.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "FarmSeason.h"
#include "FarmGameMode.h"
#include "FarmBuilding.h"
#include "FarmDisaster.h"
#include "TradeStation.h"
#include "TradeSubsystem.h"
#include "AshFarmInventorySubsystem.h"
#include "FarmPlayerController.h"
#include "PlantBed.h"
#include "PlantBase.h"
#include "HandPump.h"
#include "GreenhouseCoverComponent.h"
#include "Components/NativeWidgetHost.h"
#include "EngineUtils.h"
#if WITH_EDITOR
#include "Engine/GameViewportClient.h"
#include "Widgets/SViewport.h"
#include "ImageUtils.h"
#endif
#include "TimerManager.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Notifications/SProgressBar.h"
#include "Styling/CoreStyle.h"
#include "Brushes/SlateColorBrush.h"

namespace Greyline
{
    FName FieldTab(const ABasinAnimal& Resident)
    {
        return Resident.IsMonster() ? "FieldBeasts" : Resident.IsAirborne() ? "FieldAir" : "FieldLand";
    }

    const TCHAR* HazardTitle(FName Type)
    {
        if (Type=="AcidRain") return TEXT("Acid Rain");
        if (Type=="Sandstorm") return TEXT("Sandstorm");
        if (Type=="Radiation") return TEXT("Radiation");
        return TEXT("None");
    }
}

void UFarmTerminal::NativeConstruct()
{
    Super::NativeConstruct();
    SetIsFocusable(true);
    SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    ConsoleSurface->SetContent(SAssignNew(Surface,SOverlay).Visibility(EVisibility::SelfHitTestInvisible));
    Bind(true);
    if (auto* Market=GetWorld()->GetSubsystem<UTradeSubsystem>())
        Market->Changed.AddUObject(this,&UFarmTerminal::SyncTrade);
    if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>())
        D->Changed.AddWeakLambda(this,[this,D,LastCount=D->Count()]() mutable
        {
            // Only the crew page shows individual progress. The farm HUD shows
            // queue length, and the exploration HUD has no dispatch panel.
            const bool bCountChanged=LastCount!=D->Count();
            LastCount=D->Count();
            if (Page=="Crew") RefreshFromEvent();
            else if (bCountChanged && !Modal())
            {
                const auto* PC=GetOwningPlayer<AFarmPlayerController>();
                if (!Page.IsNone() || (PC && !PC->Exploring())) RefreshFromEvent();
            }
        });
    if (auto* S=GetWorld()->GetGameState<AFarmSeason>()) S->Changed.AddUObject(this,&UFarmTerminal::SyncSeason);
    if (auto* L=GetOwningPlayer()->GetPlayerState<AFarmLedger>()) L->Changed.AddUObject(this,&UFarmTerminal::RefreshFromEvent);
    Refresh();
}

void UFarmTerminal::NativeDestruct()
{
    if (Page=="Observe")
    {
        DetachObserved(true);
        Page=NAME_None;
    }
    Bind(false);
    if (GetWorld())
        if (auto* Market=GetWorld()->GetSubsystem<UTradeSubsystem>()) Market->Changed.RemoveAll(this);
    if (GetWorld())
        if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>()) D->Changed.RemoveAll(this);
    if (GetWorld())
        if (auto* S=GetWorld()->GetGameState<AFarmSeason>()) S->Changed.RemoveAll(this);
    if (GetOwningPlayer())
        if (auto* L=GetOwningPlayer()->GetPlayerState<AFarmLedger>()) L->Changed.RemoveAll(this);
    if (auto* Bed=Cast<APlantBed>(Target.Get())) Bed->OnDisplayChanged.RemoveAll(this);
    if (Target.IsValid()) Target->OnDestroyed.RemoveDynamic(this,&UFarmTerminal::Lost);
    if (GetWorld())
    {
        GetWorld()->GetTimerManager().ClearTimer(Dismiss);
        GetWorld()->GetTimerManager().ClearTimer(DeferredRefresh);
        GetWorld()->GetTimerManager().ClearTimer(WarningTimer);
    }
    Surface.Reset();
    Super::NativeDestruct();
}

void UFarmTerminal::Bind(bool bEnable)
{
    auto* Bus = GetWorld() ? GetWorld()->GetSubsystem<UFarmEventSubsystem>() : nullptr;
    if (!Bus) return;
    using namespace FarmEvents;
    for (auto Tag : {CropMatured(),PumpWaterChanged(),PumpWaterLow(),PumpDurabilityChanged(),PumpDurabilityLow(),
                     PumpBroken(),StockChanged(),StockLow(),CapacityChanged(),
                     DisasterStarted(),DisasterEnded(),FacilityDurabilityChanged()})
        if (auto* C = Bus->GetChannel(Tag))
        {
            if (bEnable) C->OnEvent.AddUniqueDynamic(this,&UFarmTerminal::OnChange);
            else C->OnEvent.RemoveDynamic(this,&UFarmTerminal::OnChange);
        }
}

void UFarmTerminal::RefreshFromEvent()
{
    if (!Surface || !GetWorld()) return;
    // Keep the pressed Slate button alive through mouse-up, even at 4x speed.
    // Reuse one timer for all progress, inventory and durability notifications.
    if (FSlateApplication::Get().GetPressedMouseButtons().Num())
    {
        GetWorld()->GetTimerManager().SetTimer(DeferredRefresh,this,&UFarmTerminal::RefreshFromEvent,.033f,false);
        return;
    }
    Refresh();
}

void UFarmTerminal::OnChange(const FFarmEvent& E)
{
    using namespace FarmEvents;
    if (E.Tag==DisasterStarted() || E.Tag==DisasterEnded())
        Notify(FString::Printf(TEXT("%s%s"), Greyline::HazardTitle(E.ItemId),
            E.Tag==DisasterStarted()?TEXT(" incoming. Check durability."):TEXT(" over. Repair damage with timber.")));
    else if (E.Tag==FacilityDurabilityChanged())
    {
        if (Page=="Defense" || E.Source==Target.Get() || Page=="Crew") RefreshFromEvent();
    }
    else if (E.Tag==CropMatured()) Notify(FString::Printf(TEXT("Ready to harvest    /    Bed %02d"),E.BedId));
    else if (E.Tag==PumpBroken()) Notify(TEXT("Pump broken    /    Stop drawing water"));
    else if (E.Tag==PumpWaterLow()) Notify(TEXT("Low water    /    Refill the well"));
    else if (E.Tag==PumpDurabilityLow()) Notify(TEXT("Pump durability low"));
    else if (E.Tag==StockLow())
    {
        const auto* Stock=GetGameInstance()?GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>():nullptr;
        const FString Name=Stock?Stock->ResourceLabel(E.ItemId):E.ItemId.ToString();
        Notify(FString::Printf(TEXT("Low stock    /    %s   %.0f"),*Name,E.Value));
    }
    else RefreshFromEvent();
}

void UFarmTerminal::Notify(const FString& Text)
{
    Message=Text;
    GetWorld()->GetTimerManager().SetTimer(Dismiss,this,&UFarmTerminal::ClearMessage,5.f);
    RefreshFromEvent();
}
void UFarmTerminal::SyncSeason()
{
    auto* S=GetWorld()->GetGameState<AFarmSeason>();
    auto* M=GetWorld()->GetAuthGameMode<AFarmGameMode>();
    if (S && !S->Result.IsNone()) Show("Summary");
    else if (M && !M->GetRate()) Show("Pause");
    else if (Page=="Pause") Show(NAME_None);
    else if (Page=="Dwelling")
    {
        const auto* Console=Cast<AGreylineConsole>(Target.Get());
        if (Console && bDisplayedRest!=(Console->MinutesLeft()>0)) RefreshFromEvent();
    }
    else if (!Modal())
    {
        // Movement and basin readouts are live Slate attributes. In free
        // exploration only an active hazard has a visible minute countdown.
        const auto* PC=GetOwningPlayer<AFarmPlayerController>();
        if (Page.IsNone() && PC && PC->Exploring())
        {
            const auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
            if (!Hazards || Hazards->GetActiveType().IsNone()) return;
        }
        if (!FSlateApplication::Get().GetPressedMouseButtons().Num()) Refresh();
    }
}

void UFarmTerminal::ClearMessage() { Message.Reset(); RefreshFromEvent(); }
void UFarmTerminal::SyncTrade()
{
    auto* Market=GetWorld()->GetSubsystem<UTradeSubsystem>();
    if (Market && !Market->GetLastMessage().IsEmpty()) Notify(Market->GetLastMessage());
    else RefreshFromEvent();
}

void UFarmTerminal::RepairFacility(AActor* Facility)
{
    auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    if (!Hazards || !IsValid(Facility)) { Notify(TEXT("Repair target unavailable")); return; }
    Hazards->Repair(Facility);
    Notify(Hazards->GetLastMessage());
}

void UFarmTerminal::SetTradeOffers(const TArray<FText>& Offers) { Listings=Offers; Refresh(); }

void UFarmTerminal::SelectionChanged()
{
    if (auto* Bed=Cast<APlantBed>(Target.Get())) Bed->OnDisplayChanged.RemoveAll(this);
    if (Target.IsValid()) Target->OnDestroyed.RemoveDynamic(this,&UFarmTerminal::Lost);
    Target=GetOwningPlayer<AFarmPlayerController>()->GetSelectedFarmActor();
    if (auto* Bed=Cast<APlantBed>(Target.Get()))
        Bed->OnDisplayChanged.AddWeakLambda(this,[this]()
        {
            if (Page=="Inspect" || Page=="Crew") RefreshFromEvent();
        });
    if (Target.IsValid()) Target->OnDestroyed.AddUniqueDynamic(this,&UFarmTerminal::Lost);
    if (!Target.IsValid()) Show(NAME_None);
    else if (auto* Console=Cast<AGreylineConsole>(Target.Get()))
    {
        Message.Reset();
        if (!Console->CanUse(GetOwningPlayer()))
        {
            Show(NAME_None);
            Notify(TEXT("Move closer to the console"));
        }
        else Show(Console->bResidence?"Dwelling":"Annex");
    }
    else if (auto* Lab=Cast<ASeedLab>(Target.Get()))
    {
        Message.Reset();
        if (Lab->CanUse(GetOwningPlayer())) Show("SeedLab");
        else { Show(NAME_None); Notify(TEXT("Move closer to the sample station")); }
    }
    else if (Target->IsA<ATradeStation>()) Show("Trade");
    else if (Target->IsA<APlantBed>() || Target->IsA<AHandPump>() || Target->IsA<AFarmBuilding>()) Show("Inspect");
    else Show("Stock");
}

void UFarmTerminal::Lost(AActor*)
{
    Target.Reset();
    Show(NAME_None);
}

void UFarmTerminal::ObservedLost(AActor* Actor)
{
    if (Page!="Observe" || (Observed.IsValid() && Observed.Get()!=Actor)) return;
    Observed.Reset();
    if (Surface && GetWorld() && !GetWorld()->bIsTearingDown && IsValid(GetOwningPlayer()))
        Show("Wildlife");
}

void UFarmTerminal::DetachObserved(bool bRestorePlayer)
{
    if (auto* Animal=Observed.Get())
    {
        Animal->OnDestroyed.RemoveDynamic(this,&UFarmTerminal::ObservedLost);
        Animal->SetClanView(false);
    }
    Observed.Reset();
    FieldNote.Reset();
    auto* Viewer=GetOwningPlayer();
    if (bRestorePlayer && GetWorld() && !GetWorld()->bIsTearingDown && IsValid(Viewer) && IsValid(Viewer->GetPawn()))
        Viewer->SetViewTarget(Viewer->GetPawn());
}

void UFarmTerminal::ObserveAnimal(ABasinAnimal* Animal,bool bClan)
{
    auto* Viewer=GetOwningPlayer();
    if (!Viewer || !IsValid(Animal) || Animal->IsActorBeingDestroyed() || (bClan && !Animal->IsLeader())) return;
    GetWorld()->GetTimerManager().ClearTimer(Watch);
    if (Observed.Get()!=Animal)
    {
        DetachObserved(false);
        Observed=Animal;
        Animal->OnDestroyed.AddUniqueDynamic(this,&UFarmTerminal::ObservedLost);
    }
    WildlifeTab=Greyline::FieldTab(*Animal);
    SelectedClans.Add(WildlifeTab,Animal->GetClanId());
    FieldNote.Reset();
    // Changing from a leader portrait to its clan can reuse the same view target.
    Animal->SetClanView(bClan);
    Viewer->SetViewTarget(Animal);
    Show("Observe");
}

void UFarmTerminal::Show(FName Next)
{
    const bool WasModal=Modal();
    if (Page=="Dwelling" && Next!=Page)
        if (auto* Console=Cast<AGreylineConsole>(Target.Get())) Console->EndRest();
    if (Page=="Observe" && Next!="Observe") DetachObserved(true);
    if (Next=="Trade" && Page!=Next) LotSize=1;
    Page=Next;
    auto* PC=GetOwningPlayer<AFarmPlayerController>();
    if (Modal())
    {
        PC->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(TakeWidget()));
        SetKeyboardFocus();
    }
    else if (WasModal) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
    PC->SyncFirstPersonInput();
    Refresh();
}
FReply UFarmTerminal::NativeOnPreviewKeyDown(const FGeometry& G,const FKeyEvent& E)
{
    if (E.GetKey()==EKeys::Escape || (Page=="Stock" && E.GetKey()==EKeys::I))
    {
        Command("Close");
        return FReply::Handled();
    }
    return Super::NativeOnPreviewKeyDown(G,E);
}

void UFarmTerminal::Command(FName A)
{
    auto* PC=GetOwningPlayer<AFarmPlayerController>();
    if (!PC) return;
    auto* Bed=Cast<APlantBed>(Target.Get());
    auto* Pump=Cast<AHandPump>(Target.Get());
#if WITH_EDITOR
    if (A=="TestInventoryClick" || A.ToString().StartsWith(TEXT("TestClick_")))
    {
        const FName ButtonTag=A=="TestInventoryClick"?FName("GreylineInventory"):FName(*A.ToString().Mid(10));
        TFunction<TSharedPtr<SWidget>(TSharedPtr<SWidget>)> FindKey;
        FindKey=[&](TSharedPtr<SWidget> Node)->TSharedPtr<SWidget>
        {
            if (Node->GetTag()==ButtonTag) return Node;
            FChildren* Children=Node->GetChildren();
            for (int32 i=0;Children && i<Children->Num();++i)
                if (auto Found=FindKey(Children->GetChildAt(i))) return Found;
            return nullptr;
        };
        TSharedPtr<SWidget> Key=FindKey(Surface);
        if (Key && Key->GetType()=="SButton") StaticCastSharedPtr<SButton>(Key)->SimulateClick();
        return;
    }
    if (A=="Capture")
    {
        auto View=GetWorld()->GetGameViewport()->GetGameViewportWidget();
        TArray<FColor> Pixels;
        FIntVector Size=FIntVector::ZeroValue;
        if (View && FSlateApplication::Get().TakeScreenshot(View.ToSharedRef(),Pixels,Size)
            && Pixels.Num()==Size.X*Size.Y)
        {
            for (FColor& Pixel:Pixels) Pixel.A=255;
            FImageUtils::SaveImageByExtension(*(FPaths::ProjectSavedDir()/TEXT("Greyline.png")),FImageView(Pixels.GetData(),Size.X,Size.Y));
        }
        return;
    }
#endif
    if (auto* Rules=GetWorld()->GetAuthGameMode<AFarmGameMode>())
    {
        if (A=="Restart") { Rules->RestartSeason(); return; }
        if (Page=="Summary") return;
        if (A.ToString().StartsWith(TEXT("Rate")))
        {
            Rules->Speed(FCString::Atoi(*A.ToString().Mid(4)));
            return;
        }
        if (Page=="Pause") { Rules->Speed(1); return; }
    }
    if (Page=="SeedLab" && A!="Close")
    {
        if (auto* Lab=Cast<ASeedLab>(Target.Get())) Notify(Lab->Act(PC,A));
        return;
    }
    if (Page=="Annex" || Page=="Dwelling")
    {
        auto* Console=Cast<AGreylineConsole>(Target.Get());
        if (!Console || !Console->CanUse(PC)) { Show(NAME_None); return; }
        if (Console->bResidence)
        {
            if (A=="Lamp") { Console->ToggleLights(); Refresh(); return; }
            if (A=="Rest")
            {
                if (Console->MinutesLeft()) Console->EndRest();
                else if (!Console->BeginRest()) { Notify(TEXT("Cannot rest during a hazard or near season end")); return; }
                Refresh();
                return;
            }
        }
        else if (auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>())
        {
            if (A=="FitBay")
            {
                if (Stock->GetInstalledBays()>=Stock->MaxBays) Notify(TEXT("All racks online"));
                else Notify(Stock->FitBay()?TEXT("Rack linked to storage"):TEXT("Need more timber or storage at maximum"));
                return;
            }
            if (A=="ReceiveAll")
            {
                const auto Beds=AGreylineConsole::AvailableBeds(GetWorld());
                int32 Count=0;
                for (auto* Ready:Beds)
                {
                    if (IsValid(Ready) && Ready->HarvestToWarehouse()) ++Count;
                    if (Page!="Annex") return; // The last harvest can settle the season.
                }
                Notify(FString::Printf(TEXT("Stored %d beds    /    Skipped %d beds"),Count,Beds.Num()-Count));
                return;
            }
        }
    }
    if (A=="Wildlife") { Show("Wildlife"); return; }
    if (Page=="Wildlife" || Page=="Observe")
    {
        if (A=="FieldLand" || A=="FieldAir" || A=="FieldBeasts")
        {
            WildlifeTab=A;
            Show("Wildlife");
            return;
        }
        if (Page=="Observe" && A=="NextAnimal")
        {
            const auto Herd=ABasinAnimal::Census(GetWorld());
            const int32 Current=Herd.IndexOfByKey(Observed.Get());
            if (Current==INDEX_NONE) Show("Wildlife");
            else ObserveAnimal(Herd[(Current+1)%Herd.Num()],false);
            return;
        }
        // Tags survive a change of population or a reordering of the census.
        const FString Action=A.ToString();
        const bool bMembers=Action.StartsWith(TEXT("Members_"));
        const bool bClan=Action.StartsWith(TEXT("Clan_"));
        if (Page=="Wildlife" && (bMembers || bClan || Action.StartsWith(TEXT("Observe_"))))
        {
            const FString Suffix=Action.Mid(bClan?5:8);
            if (!Suffix.IsNumeric()) return;
            const int32 Tag=FCString::Atoi(*Suffix);
            const auto Herd=ABasinAnimal::Census(GetWorld());
            const auto* Found=Herd.FindByPredicate([Tag](const ABasinAnimal* Animal)
            {
                return Animal->GetTagNumber()==Tag;
            });
            if (!Found) { Refresh(); return; }
            auto* Animal=*Found;
            if (Greyline::FieldTab(*Animal)!=WildlifeTab) return;
            if (bMembers || bClan)
            {
                if (!Animal->IsLeader()) return;
            }
            else if (Animal->GetClanId()!=SelectedClans.FindRef(WildlifeTab)) return;
            if (bMembers)
            {
                SelectedClans.Add(WildlifeTab,Animal->GetClanId());
                Refresh();
            }
            else ObserveAnimal(Animal,bClan);
            return;
        }
        if ((A=="ToClan" || A=="ToLeader" || A=="FollowYoung") && Observed.IsValid())
        {
            for (auto* Member:ABasinAnimal::Census(GetWorld()))
                if (Member->GetClanId()==Observed->GetClanId() && (A=="FollowYoung"?Member->IsYoung():Member->IsLeader()))
                {
                    ObserveAnimal(Member,A=="ToClan");
                    break;
                }
            return;
        }
        if (A=="ReverseView" && Observed.IsValid())
        {
            Observed->ReverseView();
            return;
        }
        if (A=="LogSighting" && Observed.IsValid() && !Observed->IsClanView())
        {
            FieldNote=Observed->Record()?TEXT("Recorded"):TEXT("Behavior already recorded");
            Refresh();
            return;
        }
    }
    if (Page=="Trade")
    {
        if (A=="Lot1" || A=="Lot3" || A=="Lot5")
        {
            LotSize=A=="Lot1"?1:A=="Lot3"?3:5;
            ClearMessage();
            return;
        }
        const FString Action=A.ToString();
        const bool Buying=Action.StartsWith(TEXT("Buy_"));
        if (Buying || Action.StartsWith(TEXT("Sell_")))
        {
            if (auto* Station=ATradeStation::Find(GetWorld()))
                Station->RequestTrade(FName(*Action.Mid(Buying?4:5)),LotSize,Buying);
            else Notify(TEXT("Trade post offline"));
            return;
        }
    }
    if (A=="Repair" && Page=="Inspect") { RepairFacility(Target.Get()); return; }
    if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>())
    {
        if (A=="Crew") { ClearMessage(); Show("Crew"); return; }
        const auto Op=A.ToString();
        if (Op.StartsWith(TEXT("Job")))
        {
            if (!D->Submit(FName(*Op.Mid(3)),Bed,FVector::ZeroVector)) Notify(TEXT("Station busy or requirements unmet"));
            else ClearMessage();
            return;
        }
        if (Op.StartsWith(TEXT("Locate")))
        {
            const int32 Id=FCString::Atoi(*Op.Mid(6));
            for (auto Weak:D->Crew)
                if (Weak.IsValid() && Weak->Number==Id)
                {
                    Show(NAME_None);
                    PC->SetViewTargetWithBlend(Weak.Get(),.25f);
                    GetWorld()->GetTimerManager().SetTimer(Watch,FTimerDelegate::CreateWeakLambda(PC,[PC]()
                    {
                        if (PC->GetPawn()) PC->SetViewTargetWithBlend(PC->GetPawn(),.25f);
                    }),3.f,false);
                    break;
                }
            return;
        }
        if (Op.StartsWith(TEXT("Cancel"))) { D->Cancel(FCString::Atoi(*Op.Mid(6))); return; }
        if (A=="Contract") { Show(NAME_None); PC->BeginPlacement(true); Notify(TEXT("Choose a site and confirm dispatch")); return; }
    }
    if (A=="Close") { Show(NAME_None); ClearMessage(); }
    else if (A=="Stock" || A=="Build" || A=="Trade" || A=="Defense" || A=="Help") Show(A);
    else if (A=="All" || A=="Seed" || A=="Harvest" || A=="Material" || A=="Water" || A=="Combat")
    {
        Filter=A=="All"?NAME_None:A;
        Refresh();
    }
    else if (A=="Place")
    {
        Show(NAME_None);
        PC->BeginPlacement();
        Notify(TEXT("Place shelter on open ground    /    RMB to cancel"));
    }
    else if (A=="Upgrade") Notify(PC->UpgradeSelectedBed()?TEXT("Greenhouse installed"):TEXT("Select a basic bed and bring 3 timber"));
    else if (A=="Press" && Pump)
    {
        const float Added=Pump->PressPump();
        Notify(Added>0?FString::Printf(TEXT("Water reserve    +%.0f"),Added):FString(Pump->GetDurability()<=0?TEXT("Well broken"):TEXT("Well full")));
    }
    else if (A=="Collect" && Bed) Notify(Bed->HarvestToWarehouse()?TEXT("Harvest stored"):TEXT("Not ripe or storage full"));
    else if ((A=="Carrot" || A=="Cabbage" || ASeedLab::Unlocked(GetWorld(),A)) && Bed) Notify(Bed->PlantSeed(A)?TEXT("Seeds planted"):TEXT("Check seed stock and bed"));
    else if (A=="StoredWater" && Bed)
    {
        auto* Stock=GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>();
        if (!Stock || Stock->GetQuantity("Water")<1) { Notify(TEXT("Buy water at the trade post first")); return; }
        // One sealed can is opened only when the bed accepts water. M02's
        // pump tank remains a separate source with its own durability cost.
        const float Used=Bed->IsOperational()?Bed->ApplyWater(25.f):0.f;
        if (Used<=0.f) { Notify(TEXT("Check bed condition and moisture")); return; }
        Stock->RemoveResource("Water",1);
        Notify(FString::Printf(TEXT("Used 1 stored water. Moisture +%.1f"),Used));
    }
    else if (A=="Irrigate" && Bed)
    {
        AHandPump* Well=nullptr;
        for (TActorIterator<AHandPump> It(GetWorld());It;++It)
            if (It->GetDurability()>0 && It->GetCurrentWater()>0 && (!Well || It->GetDistanceTo(Bed)<Well->GetDistanceTo(Bed))) Well=*It;
        float Amount=Well?Well->WaterBed(Bed,25):0;
        Notify(Amount>0?FString::Printf(TEXT("Water applied    +%.1f"),Amount):FString(TEXT("Check well and soil capacity")));
    }
}

namespace Greyline
{
    const FLinearColor Ink=FColor::FromHex("221F1CF5");
    const FLinearColor Umber=FColor::FromHex("4A3E36FF");
    const FLinearColor Recess=FColor::FromHex("322C27FF");
    const FLinearColor Scrim=FColor::FromHex("1D19168C");
    const FLinearColor Cream=FColor::FromHex("F6ECD8FF");
    const FLinearColor Amber=FColor::FromHex("F2B361FF");
    const FLinearColor Mist=FColor::FromHex("CBC1AEFF");
    const FLinearColor Leaf=FColor::FromHex("B5D198FF");
    const FLinearColor Blue=FColor::FromHex("93CADAFF");
    const FButtonStyle& KeyStyle()
    {
        static const FButtonStyle Style=FButtonStyle()
            .SetNormal(FSlateColorBrush(FLinearColor::White))
            .SetHovered(FSlateColorBrush(FLinearColor(1.55f,1.42f,1.2f)))
            .SetPressed(FSlateColorBrush(FLinearColor(0.77f,0.77f,0.77f)))
            .SetNormalPadding(FMargin(0,1)).SetPressedPadding(FMargin(0,2,0,0));
        return Style;
    }
    const FProgressBarStyle& Gauge()
    {
        static const FProgressBarStyle Style=FProgressBarStyle()
            .SetBackgroundImage(FSlateColorBrush(Umber))
            .SetFillImage(FSlateColorBrush(FLinearColor::White));
        return Style;
    }
    TSharedRef<STextBlock> Label(const FString& S,int Size=15,FLinearColor C=Cream)
    {
        return SNew(STextBlock).Text(FText::FromString(S)).ColorAndOpacity(C)
            .Font(FCoreStyle::GetDefaultFontStyle(Size>=16?"Bold":"Regular",Size));
    }
    TSharedRef<SBorder> Plate(TSharedRef<SWidget> W,FLinearColor C=Ink,float Pad=14)
    {
        return SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(C).Padding(Pad)[W];
    }
    TSharedRef<SHorizontalBox> Pair(TSharedRef<SWidget> Left,TSharedRef<SWidget> Right)
    {
        return SNew(SHorizontalBox)
            +SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[Left]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Right];
    }

    FName Forecast(const UFarmDisasterSubsystem& Hazards, const AFarmSeason& Season, int32 Deadline, int32& Day)
    {
        if (!Hazards.GetActiveType().IsNone()) return Hazards.GetActiveType();
        for (Day=Season.Day+(Season.Minute>=Hazards.GetStartMinute());Day<=Deadline;++Day)
        {
            const FName Type=Hazards.GetScheduledType(Day);
            if (!Type.IsNone()) return Type;
        }
        return NAME_None;
    }

    FString Protection(UFarmDisasterSubsystem& Hazards,AActor* Facility,FName Type)
    {
        if (Type.IsNone()) return TEXT("No alerts");
        const float Factor=Hazards.GetDamageMultiplier(Facility,Type);
        if (Factor<=0) return TEXT("Immune");
        if (Factor>=1) return TEXT("Exposed");
        return FString::Printf(TEXT("Damage -%.0f%%"),(1.f-Factor)*100);
    }
}

void UFarmTerminal::Refresh()
{
    using namespace Greyline;
    auto* PC=GetOwningPlayer<AFarmPlayerController>();
    auto* Dispatch=GetWorld()->GetSubsystem<UFarmDispatch>();
    auto* Bed=Cast<APlantBed>(Target.Get());
    auto* Stock=GetGameInstance()?GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>():nullptr;
    if (!PC || !Stock || !Surface) return;
    GetWorld()->GetTimerManager().ClearTimer(DeferredRefresh);
    GetWorld()->GetTimerManager().ClearTimer(WarningTimer);
    Surface->ClearChildren();
    auto Button=[this](const FString& Title,FName Action,bool Highlight=false)
    {
        return SNew(SButton).Tag(Action=="Stock"?FName("GreylineInventory"):Action).ButtonStyle(&KeyStyle()).IsFocusable(false).ContentPadding(FMargin(14,9))
            .ButtonColorAndOpacity(Highlight?Amber:Umber).HAlign(HAlign_Center)
            .OnClicked_Lambda([Weak=TWeakObjectPtr<UFarmTerminal>(this),Action]()
            {
                if (Weak.IsValid()) Weak->Command(Action);
                return FReply::Handled();
            })[Label(Title,15,Highlight?Ink:Cream)];
    };
    auto Put=[this](EHorizontalAlignment X,EVerticalAlignment Y,FMargin M,TSharedRef<SWidget> Widget)
    {
        Surface->AddSlot().HAlign(X).VAlign(Y).Padding(M)[Widget];
    };
    auto Row=[](TSharedRef<SHorizontalBox> R,TSharedRef<SWidget> Item)
    {
        R->AddSlot().AutoWidth().Padding(2,0).VAlign(VAlign_Center)[Item];
    };
    // The journal and the viewfinder read the same live animal. Time continues
    // to pass, without rebuilding the camera controls on every gameplay tick.
    auto Live=[](ABasinAnimal* Animal)
    {
        auto Text=Label(TEXT(""),14,Leaf);
        Text->SetAutoWrapText(true);
        Text->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<ABasinAnimal>(Animal)]()
        {
            return FText::FromString(Weak.IsValid()?Weak->StatusText():FString(TEXT("Target gone")));
        }));
        return Text;
    };
    if (Page=="Observe")
    {
        auto* Animal=Observed.Get();
        if (!Animal)
        {
            Put(HAlign_Center,VAlign_Bottom,FMargin(32),Button(TEXT("Field guide"),"Wildlife",true));
            return;
        }
        const bool bClan=Animal->IsClanView();
        auto Card=SNew(SVerticalBox);
        const FString Heading=FString::Printf(TEXT("Group %02d    /    %s"),Animal->GetClanId(),
            bClan?*Animal->ClanTitle():*Animal->NamePlate());
        Card->AddSlot().AutoHeight()[Label(Heading,19,Amber)];
        auto Status=SNew(SHorizontalBox);
        if (bClan) Row(Status,Label(TEXT("Leader    "),15,Mist));
        Row(Status,Live(Animal));
        Card->AddSlot().AutoHeight().Padding(0,6,0,0)[Status];
        Put(HAlign_Left,VAlign_Top,FMargin(32),Plate(Card,Ink,15));
        Put(HAlign_Right,VAlign_Top,FMargin(32),Button(TEXT("Exit    Esc"),"Close"));
        auto Actions=SNew(SHorizontalBox);
        if (!bClan)
        {
            Row(Actions,Button(TEXT("Record"),"LogSighting",true));
            Row(Actions,Button(TEXT("Group"),"ToClan"));
        }
        if (bClan || Animal->IsYoung()) Row(Actions,Button(TEXT("Leader"),"ToLeader"));
        if (!Animal->IsYoung()) Row(Actions,Button(TEXT("Young"),"FollowYoung",bClan));
        Row(Actions,Button(TEXT("Side"),"ReverseView"));
        Row(Actions,Button(TEXT("Next"),"NextAnimal"));
        Row(Actions,Button(TEXT("Guide"),"Wildlife"));
        auto Note=Label(TEXT("Select an individual to record behavior"),14,Mist);
        Note->SetAutoWrapText(true);
        if (!bClan)
            Note->SetText(TAttribute<FText>::CreateLambda([Weak=Observed]()
            {
                return FText::FromString(Weak.IsValid()?Weak->Notes():FString());
            }));
        auto Bar=SNew(SVerticalBox);
        Bar->AddSlot().AutoHeight().Padding(2,0,0,6)[Label(Animal->Account(),15)];
        Bar->AddSlot().AutoHeight()[Pair(Note,Actions)];
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,24),
            SNew(SBox).WidthOverride(1100)[Plate(Bar,Ink,14)]);
        if (!FieldNote.IsEmpty())
            Put(HAlign_Right,VAlign_Top,FMargin(0,96,32,0),Plate(Label(FieldNote,14,Ink),Amber,8));
        return;
    }
    auto* Rules=GetWorld()->GetAuthGameMode<AFarmGameMode>();
    auto* Season=GetWorld()->GetGameState<AFarmSeason>();
    auto* Account=PC->GetPlayerState<AFarmLedger>();
    auto* Hazards=GetWorld()->GetSubsystem<UFarmDisasterSubsystem>();
    const bool bTravelHUD=Page.IsNone() && PC->Exploring();
    const bool Active=Hazards && !Hazards->GetActiveType().IsNone();
    int32 ForecastDay=0;
    const FName Risk=(!bTravelHUD || Active) && Hazards && Season && Rules
        ? Forecast(*Hazards,*Season,Rules->Deadline,ForecastDay) : NAME_None;
    FString Advisory=TEXT("No hazards forecast this season");
    if (Active)
        Advisory=FString::Printf(TEXT("%s active    /    %d min left"),HazardTitle(Risk),Hazards->GetMinutesLeft());
    else if (!Risk.IsNone())
        Advisory=FString::Printf(TEXT("Day %d   %02d:%02d    /    %s"),ForecastDay,
            Hazards->GetStartMinute()/60,Hazards->GetStartMinute()%60,HazardTitle(Risk));
    if (!PC->Exploring() && Rules && Season && Account)
    {
        const auto Clock=FString::Printf(TEXT("DAY  %02d    %02d:%02d    %s    Funds  %d"),
            Season->Day,Season->Minute/60,Season->Minute%60,*Season->Weather,Account->GetBalance());
        auto Strip=SNew(SHorizontalBox);
        Row(Strip,Label(Clock+TEXT("   "),16));
        for (int32 Rate : {0,1,2,4})
            Row(Strip,Button(Rate?FString::Printf(TEXT("%d×"),Rate):FString(TEXT("Pause")),
                FName(*FString::Printf(TEXT("Rate%d"),Rate)),Rules->GetRate()==Rate));
        Put(HAlign_Center,VAlign_Top,FMargin(0,24),Plate(Strip,Ink,6));
        const auto Goal=FString::Printf(TEXT("Recovery    /    %d days      Harvest  %d / %d      Builds  %d / %d"),
            Rules->Deadline,Season->Harvested,Rules->TargetProduce,Season->Facilities,Rules->TargetFacilities);
        Put(HAlign_Left,VAlign_Top,FMargin(24,90,0,0),Plate(Label(Goal,14,Mist),Ink,10));
    }
    auto Logo=SNew(SHorizontalBox);
    Row(Logo,Plate(Label(TEXT(" 04 "),18,Ink),Amber,7));
    Row(Logo,Label(TEXT("   G R E Y L I N E  "),15));
    Put(HAlign_Left,VAlign_Top,FMargin(24),Plate(Logo,Ink,6));
    const auto Total=bTravelHUD ? FString() : FString::Printf(TEXT("Storage  %02d / %d   Timber  %02d"),Stock->GetUsedCapacity(),Stock->GetCapacity(),Stock->GetQuantity("Wood"));
    if (!PC->Exploring())
    {
        Put(HAlign_Right,VAlign_Top,FMargin(24),Plate(Label(Total,15,Cream)));
        auto Bar=SNew(SHorizontalBox);
        Row(Bar,Button(TEXT("Stock    I"),"Stock"));
        Row(Bar,Button(TEXT("Build"),"Build"));
        Row(Bar,Button(TEXT("Crew"),"Crew"));
        Row(Bar,Button(TEXT("Trade"),"Trade"));
        Row(Bar,Button(TEXT("Hazards"),"Defense",Active));
        Row(Bar,Button(TEXT("Fauna"),"Wildlife"));
        Row(Bar,Button(TEXT("Help"),"Help"));
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,22),Plate(Bar,Ink,6));
    }
    if (!Modal() && (Active || !PC->Exploring()))
        Put(HAlign_Right,VAlign_Top,FMargin(0,86,24,0),
            Plate(Label(Advisory,14,Active?Ink:Mist),Active?Amber:Ink,10));
    if (!Modal() && Dispatch && Dispatch->Queue.Num() && !PC->Exploring())
        Put(HAlign_Left,VAlign_Top,FMargin(24,142,0,0),Plate(Label(FString::Printf(TEXT("Crew    /    %d jobs"),Dispatch->Queue.Num()),14,Amber),Ink,10));
    if (!Modal() && !Message.IsEmpty()) Put(HAlign_Left,VAlign_Bottom,FMargin(24,0,0,PC->Exploring()?175:132),Plate(Label(Message,15,Amber)));
    if (!Modal() && PC->Exploring() && PC->GetPawn())
    {
        // A monster can finish its warning before the next calendar minute.
        auto Warning=Label(TEXT(""),16,Amber);
        auto Banner=Plate(Warning,Ink,12);
        Banner->SetVisibility(EVisibility::Collapsed);
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,165),Banner);
        auto UpdateWarning=FTimerDelegate::CreateWeakLambda(this,[this,Warning,Banner]()
        {
            FString Alert;
            if (const auto* Visitor=GetOwningPlayerPawn())
            {
                for (TActorIterator<ABasinAnimal> It(GetWorld()); It; ++It)
                {
                    if (!It->IsMonster() || !It->IsLeader()) continue;
                    Alert=It->WarningText(Visitor->GetActorLocation());
                    if (!Alert.IsEmpty()) break;
                }
            }
            if (Alert==Warning->GetText().ToString()) return;
            Warning->SetText(FText::FromString(Alert));
            Banner->SetVisibility(Alert.IsEmpty()?EVisibility::Collapsed:EVisibility::HitTestInvisible);
        });
        UpdateWarning.Execute();
        GetWorld()->GetTimerManager().SetTimer(WarningTimer,UpdateWarning,.3f,true);
    }
    if (Page.IsNone() && PC->IsDriving())
    {
        auto Bar=SNew(SHorizontalBox);
        Row(Bar,Plate(Label(TEXT(" 06 "),18,Ink),Amber,7));
        auto Speed=Label(TEXT(""),17,Cream);
        Speed->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<AFarmPlayerController>(PC)]()
        {
            const float Kmh=Weak.IsValid()?Weak->GetRoverSpeedKmh():0.f;
            return FText::FromString(FString::Printf(TEXT("  %s   %02d km/h"),Kmh<-.5f?TEXT("R"):Kmh>.5f?TEXT("D"):TEXT("P"),FMath::RoundToInt(FMath::Abs(Kmh))));
        }));
        Row(Bar,Speed);
        Row(Bar,Label(TEXT("     W S Drive    A D Steer    Space Brake    F View    G / RMB Exit at rest  "),14,Mist));
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,24),Plate(Bar,Ink,8));
    }
    else if (Page.IsNone() && PC->IsJetpackActive())
    {
        auto Bar=SNew(SHorizontalBox);
        auto Gear=Label(TEXT(""),16,Ink);
        Gear->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<AFarmPlayerController>(PC)]()
        {
            if (!Weak.IsValid()) return FText::GetEmpty();
            return FText::FromString(FString::Printf(TEXT(" Jet  %d / 5  %s"), Weak->GetJetpackGear(),
                Weak->IsSprinting()?TEXT("Boost "):TEXT("")));
        }));
        auto Readout=Label(TEXT(""),16,Cream);
        Readout->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<AFarmPlayerController>(PC)]()
        {
            if (!Weak.IsValid() || !Weak->GetPawn()) return FText::GetEmpty();
            const auto Velocity=Weak->GetPawn()->GetVelocity()*UGameplayStatics::GetGlobalTimeDilation(Weak.Get());
            return FText::FromString(FString::Printf(TEXT("   Alt %.1f m    %.1f / %.1f m/s"),
                Weak->GetJetpackAltitudeMeters(),Velocity.Size2D()*.01,
                Weak->GetJetpackCruiseMps()*(Weak->IsSprinting()?1.25f:1.f)));
        }));
        Row(Bar,Plate(Gear,Blue,7));
        Row(Bar,Readout);
        Row(Bar,Label(TEXT("     1-5 / Wheel   Space Up   Ctrl Down   Shift Boost   J Off  "),14,Mist));
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,24),Plate(Bar,Ink,8));
    }
    else if (Page.IsNone() && !PC->IsFirstPerson() && PC->CanEnterRover())
    {
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,PC->Exploring()?28:100),
            Plate(Label(TEXT("G / RMB    Drive Truck 06"),16,Amber),Ink,11));
    }
    if (Page.IsNone() && !PC->IsDriving() && PC->IsJetpackActive() && PC->IsFirstPerson())
    {
        Put(HAlign_Center,VAlign_Center,FMargin(0),Plate(Plate(SNew(SBox).WidthOverride(3).HeightOverride(3),Cream,0),Ink,1));
        if (PC->InteractionHint()=="BreakWindow")
            Put(HAlign_Center,VAlign_Center,FMargin(0,112,0,0),Plate(Label(TEXT("H    Break glass"),15,Amber),Ink,9));
    }
    if (Page.IsNone() && PC->Exploring())
    {
        const TWeakObjectPtr<AFarmPlayerController> Player(PC);
        auto CaptionText = Label(TEXT(""), 14, Cream);
        CaptionText->SetWrapTextAt(488.f);
        CaptionText->SetText(TAttribute<FText>::CreateLambda([Player]()
        {
            return Player.IsValid() && IsValid(Player->Basin)
                ? FText::FromString(Player->Basin->Readout()) : FText::GetEmpty();
        }));
        Put(HAlign_Left,VAlign_Top,FMargin(24,94,0,0),SNew(SBox)
            .Visibility_Lambda([Player]()
            {
                return Player.IsValid() && IsValid(Player->Basin) && !Player->Basin->Readout().IsEmpty()
                    ? EVisibility::HitTestInvisible : EVisibility::Collapsed;
            })[Plate(CaptionText,Ink,13)]);
    }
    if (Page.IsNone()) return;
    if (Modal())
        Put(HAlign_Fill,VAlign_Fill,FMargin(0),Plate(SNullWidget::NullWidget,Scrim,0));
    auto List=SNew(SVerticalBox);
    auto Add=[List](TSharedRef<SWidget> W){List->AddSlot().AutoHeight().Padding(0,5)[W];};
    auto Meter=[&](FString Title,float N,float Max,FLinearColor C)
    {
        Add(Pair(Label(Title,14,Mist),Label(FString::Printf(TEXT("%.0f  /  %.0f"),N,Max),15)));
        Add(SNew(SBox).HeightOverride(7)[SNew(SProgressBar).Style(&Gauge()).Percent(Max>0?FMath::Clamp(N/Max,0.f,1.f):0.f).FillColorAndOpacity(C)]);
    };
    FString Caption;
    if (Page=="SeedLab")
    {
        auto* Lab=Cast<ASeedLab>(Target.Get());
        if (!Lab) return;
        const bool Field=Lab->SiteIndex>=0;
        Caption=Field?TEXT("Fieldwork    /    Sample cache"):Lab->bHatch?TEXT("Seed Lab    /    Intake"):TEXT("Seed Lab    /    Analysis");
        int32 Count=0;
        for (int32 I=0;I<3;++I) Count+=Lab->Stage(I)==ERecoveryStage::Archived;
        if (!Field) Meter(TEXT("Season archive"),Count,3,Leaf);
        for (int32 I=0;I<3;++I)
        {
            if (Field && Lab->SiteIndex!=I) continue;
            const auto& Crop=ASeedLab::Crops[I];
            const auto State=Lab->Stage(I);
            const bool Done=State==ERecoveryStage::Archived;
            const FString Status=Done?FString::Printf(TEXT("%s   ·   Stock %d"),Crop.Name,Stock->GetQuantity(Crop.Seed())):
                State==ERecoveryStage::Field?TEXT("In field"):State==ERecoveryStage::Carried?TEXT("Bagged"):TEXT("Pending");
            Add(Pair(Label(Crop.Site,15),Label(Status,15,Done?Leaf:Amber)));
            const FName Key=Lab->ActionFor(I);
            if (!Key.IsNone() && (!Done || Stock->GetQuantity(Crop.Seed())==0))
                Add(Button(Field?TEXT("Collect sample"):Done?TEXT("Replace seed    +1"):State==ERecoveryStage::Carried?
                    TEXT("Register"):TEXT("Analyze    +3 seeds"),Key,true));
        }
        Add(Label(Field?TEXT("Find the red-striped lab south of the fields."):Lab->bHatch?
            TEXT("Use the analyzer on your left as you enter."):TEXT("Claim a replacement once your seeds run out."),14,Mist));
    }
    if (Page=="Annex")
    {
        Caption=TEXT("03    /    Warehouse console");
        Meter(TEXT("Total stock"),Stock->GetUsedCapacity(),Stock->GetCapacity(),Amber);
        Add(Label(FString::Printf(TEXT("Racks   %d / %d       Timber   %d"),
            Stock->GetInstalledBays(),Stock->MaxBays,Stock->GetQuantity("Wood")),15,Mist));
        if (Stock->GetInstalledBays()<Stock->MaxBays)
            Add(Button(FString::Printf(TEXT("Add row   +%d slots   /   %d timber"),
                Stock->SlotsPerBay,Stock->NextBayCost()),"FitBay",true));
        else Add(Label(TEXT("Both rows online"),15,Leaf));
        Add(Label(TEXT("Harvest in bed order. Assigned beds are skipped."),14,Mist));
        Add(Label(TEXT("If a batch won't fit, it stays on the bed."),14,Mist));
        Add(Button(TEXT("Harvest all"),"ReceiveAll"));
        Add(Button(TEXT("View stock"),"Stock"));
    }
    if (Page=="Dwelling")
    {
        Caption=TEXT("01    /    Sundial Cabin");
        if (auto* Console=Cast<AGreylineConsole>(Target.Get()))
        {
            Add(Label(Advisory,14,Active?Amber:Mist));
            auto Clock=Label(TEXT(""),16,Cream);
            Clock->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<AGreylineConsole>(Console)]()
            {
                const auto* S=Weak.IsValid()?Weak->GetWorld()->GetGameState<AFarmSeason>():nullptr;
                if (!S) return FText::GetEmpty();
                return FText::FromString(FString::Printf(TEXT("Day %d    %02d:%02d     %s"),S->Day,S->Minute/60,S->Minute%60,
                    Weak->MinutesLeft()?*FString::Printf(TEXT("Resting    %d min left"),Weak->MinutesLeft()):TEXT("Awake")));
            }));
            Add(Clock);
            Add(Button(Console->LightsOn()?TEXT("Lights off"):TEXT("Lights on"),"Lamp"));
            bDisplayedRest=Console->MinutesLeft()>0;
            Add(Button(bDisplayedRest?TEXT("Wake up"):TEXT("Rest 2 hours    /    4x"),"Rest",true));
            Add(Label(TEXT("Farm stays active. Hazards or closing this panel end rest."),14,Mist));
        }
    }
    if (Page=="Wildlife")
    {
        Caption=TEXT("Fieldwork    /    Greyline fauna");
        const auto Herd=ABasinAnimal::Census(GetWorld());
        auto Tabs=SNew(SHorizontalBox);
        Row(Tabs,Button(TEXT("Ground"),"FieldLand",WildlifeTab=="FieldLand"));
        Row(Tabs,Button(TEXT("Air"),"FieldAir",WildlifeTab=="FieldAir"));
        Row(Tabs,Button(TEXT("Mutants"),"FieldBeasts",WildlifeTab=="FieldBeasts"));
        TArray<ABasinAnimal*> Leaders;
        for (auto* Animal:Herd)
            if (Animal->IsLeader() && FieldTab(*Animal)==WildlifeTab) Leaders.Add(Animal);
        Add(Pair(Tabs,Label(FString::Printf(TEXT("Active %d / %d    ·    Groups %d"),
            Herd.Num(),ABasinAnimal::PopulationLimit(),Leaders.Num()),15,Mist)));
        if (Leaders.IsEmpty())
        {
            SelectedClans.Remove(WildlifeTab);
            Add(Plate(Label(TEXT("No active groups here. Switch categories or visit a habitat listed below."),15,Cream),Umber,12));
        }
        else
        {
            const int32 Previous=SelectedClans.FindRef(WildlifeTab);
            const auto* Match=Leaders.FindByPredicate([Previous](const ABasinAnimal* Animal){ return Animal->GetClanId()==Previous; });
            auto* Selection=Match?*Match:Leaders[0];
            SelectedClans.Add(WildlifeTab,Selection->GetClanId());
            auto Clans=SNew(SVerticalBox);
            auto Members=SNew(SVerticalBox);
            Clans->AddSlot().AutoHeight().Padding(0,6)[Label(TEXT("Group    /    Leader status"),15,Mist)];
            Members->AddSlot().AutoHeight().Padding(0,6)[Label(FString::Printf(TEXT("Group %02d    ·    %s    /    Members"),
                Selection->GetClanId(),*Selection->GetHabitatName()),15,Amber)];
            for (auto* Leader:Leaders)
            {
                const bool Selected=Leader==Selection;
                auto Info=SNew(SVerticalBox);
                // Keep both age counts visible beside the controls for four-digit city tags.
                auto Title=Label(FString::Printf(TEXT("%02d  %s"),Leader->GetClanId(),*Leader->ClanTitle()),15,Selected?Amber:Cream);
                Title->SetAutoWrapText(true);
                Info->AddSlot().AutoHeight()[Title];
                Info->AddSlot().AutoHeight().Padding(0,3,0,0)[Live(Leader)];
                auto Controls=SNew(SHorizontalBox);
                Row(Controls,Button(TEXT("Members"),FName(*FString::Printf(TEXT("Members_%d"),Leader->GetTagNumber())),Selected));
                Row(Controls,Button(TEXT("Group"),FName(*FString::Printf(TEXT("Clan_%d"),Leader->GetTagNumber()))));
                Clans->AddSlot().AutoHeight().Padding(0,2)[Plate(Pair(Info,Plate(Controls,Ink,3)),Umber,7)];
            }
            for (auto* Member:Herd)
            {
                if (Member->GetClanId()!=Selection->GetClanId()) continue;
                auto Info=SNew(SVerticalBox);
                auto Nameplate=Label(Member->NamePlate(),16,Member->IsYoung()?Blue:Cream);
                Nameplate->SetAutoWrapText(true);
                Info->AddSlot().AutoHeight()[Nameplate];
                Info->AddSlot().AutoHeight().Padding(0,3,0,0)[Live(Member)];
                const FName Key(*FString::Printf(TEXT("Observe_%d"),Member->GetTagNumber()));
                auto Link=Button(FString::Printf(TEXT("Observe · %d"),Member->GetRecordCount()),Key,true);
                Members->AddSlot().AutoHeight().Padding(0,2)[Plate(Pair(Info,Link),Umber,7)];
            }
            Add(SNew(SHorizontalBox)
                +SHorizontalBox::Slot().FillWidth(1.17f).Padding(0,0,9,0)[Clans]
                +SHorizontalBox::Slot().FillWidth(1).Padding(9,0,0,0)[Members]);
        }
        auto Guide=Label(ABasinAnimal::Distribution(GetWorld(),WildlifeTab),14,Cream);
        Guide->SetAutoWrapText(true);
        Add(Pair(Label(TEXT("Range    /    Habitat and activity"),15,Amber),
            Label(TEXT("Groups rotate when the guide closes."),14,Mist)));
        Add(Plate(Guide,Umber,10));
        if (!Leaders.IsEmpty())
            Add(Label(WildlifeTab=="FieldBeasts"?TEXT("Approach on foot to trigger a warning. Keep clear of hostile creatures."):
                TEXT("Choose Members or Group. Time continues while observing. Records last one session."),14,Mist));
    }
    if (Page=="Stock")
    {
        Caption=TEXT("04    /    Warehouse desk");
        Meter(TEXT("Capacity"),Stock->GetUsedCapacity(),Stock->GetCapacity(),Amber);
        auto Tabs=SNew(SHorizontalBox);
        for (auto K : {FName("All"),FName("Seed"),FName("Harvest"),FName("Material"),FName("Water"),FName("Combat")})
            Row(Tabs,Button(K=="All"?TEXT("All"):K=="Seed"?TEXT("Seeds"):K=="Harvest"?TEXT("Crops"):K=="Material"?TEXT("Materials"):K=="Water"?TEXT("Water"):TEXT("Gear"),K,Filter==K || (K=="All" && Filter.IsNone())));
        Add(Tabs);
        for (const auto& E:Stock->GetEntries(Filter,true))
        {
            const auto Name=E.DisplayName.IsEmpty()?E.ResourceId.ToString():E.DisplayName.ToString();
            const auto Mark=E.Category=="Seed"?TEXT("SEED"):E.Category=="Harvest"?TEXT("CROP"):E.Category=="Water"?TEXT("H2O"):E.Category=="Combat"?TEXT("GEAR"):TEXT("MAT");
            auto Tile=SNew(SHorizontalBox);
            Row(Tile,SNew(SBox).WidthOverride(65)[Label(Mark,12,E.Category=="Water"?Blue:Leaf)]);
            Row(Tile,Label(Name));
            Add(Plate(Pair(Tile,Label(FString::Printf(TEXT("×  %02d"),E.Quantity),16,E.Quantity?Cream:Mist)),Umber,10));
        }
        Add(Label(TEXT("Stored water and well reserves are separate."),13,Mist));
    }
    if ((Page=="Summary" || Page=="Pause") && Rules && Season)
    {
        Caption=Page=="Pause"?TEXT("09    /    Paused"):Season->Result=="Recovered"?TEXT("Reserve restored"):TEXT("Time up    /    Recovery incomplete");
        Add(Label(FString::Printf(TEXT("DAY %02d     Score     %d"),Season->Day,Season->Score),20,Amber));
        Add(Label(FString::Printf(TEXT("Harvest %d    Builds %d    Jobs %d"),Season->Harvested,Season->Facilities,Season->Jobs)));
        if (Page=="Pause") Add(Button(TEXT("Resume"),"Rate1",true));
        Add(Button(TEXT("Restart    /    Clear session"),"Restart"));
    }
    if (Page=="Crew" && Dispatch)
    {
        Caption=TEXT("10    /    Crew dispatch");
        if (Dispatch->Crew.IsEmpty()) Add(Label(TEXT("Waiting for farm navigation"),15,Amber));
        for (auto Weak:Dispatch->Crew)
        {
            if (auto* Worker=Weak.Get())
            {
                auto* Work=Worker->Work.Get();
                const auto Phase=Work->Phase;
                const TCHAR* Status=Phase=="Idle"?TEXT("Idle"):Phase=="ToPump"?TEXT("To well"):
                    Phase=="ToSite"?TEXT("To site"):Phase=="Fill"?TEXT("Drawing water"):Phase=="Work"?TEXT("Working"):TEXT("Returning");
                Add(Plate(Pair(Label(FString::Printf(TEXT("W-%02d      %s    /    Water %.1f"),Worker->Number,Status,Work->Carried),15,Cream),
                    Button(TEXT("Locate"),FName(*FString::Printf(TEXT("Locate%d"),Worker->Number)))),Umber,8));
                if (Phase=="Work" || Phase=="Fill") Meter(TEXT("Progress"),100*Work->Elapsed/Work->Duration,100,Leaf);
            }
        }
        if (Bed && Dispatch->Queue.ContainsByPredicate([Bed](const auto& O){return O.Bed.Get()==Bed;}))
            Add(Label(FString::Printf(TEXT("Bed %02d busy    /    Finish or cancel the current job"),Bed->BedID),14,Mist));
        else if (Bed)
        {
            Add(Label(FString::Printf(TEXT("Dispatch to bed %02d"),Bed->BedID),15,Amber));
            auto Options=SNew(SHorizontalBox);
            for (FName K:{FName("Carrot"),FName("Cabbage"),FName("Irrigate"),FName("Collect"),FName("Upgrade"),FName("Repair")})
                if (Bed->AcceptsWork(K))
                    Row(Options,Button(UFarmDispatch::Title(K),FName(*(TEXT("Job")+K.ToString()))));
            Add(Options);
            for (const auto& Crop:ASeedLab::Crops)
                if (Bed->AcceptsWork(Crop.Row))
                    Add(Button(UFarmDispatch::Title(Crop.Row),FName(*(TEXT("Job")+Crop.Row.ToString()))));
        }
        else Add(Label(TEXT("Select a bed to assign work. Pick build sites in Build."),14,Mist));
        if (!Dispatch->Last.IsEmpty()) Add(Label(Dispatch->Last,14,Amber));
        for (const auto& Order:Dispatch->Queue)
        {
            FString Who=Order.Assigned.IsValid()?FString::Printf(TEXT("W-%02d"),Order.Assigned->Number):FString(TEXT("Queued"));
            FString Where=Order.Bed.IsValid()?FString::Printf(TEXT("Bed %02d"),Order.Bed->BedID):FString(TEXT("Site"));
            Add(Pair(Label(FString::Printf(TEXT("#%02d   %s   /   %s   /   %s"),Order.Id,*Who,*Where,*UFarmDispatch::Title(Order.Kind))),
                Button(TEXT("Cancel"),FName(*FString::Printf(TEXT("Cancel%d"),Order.Id)))));
        }
    }
    if (Page=="Help")
    {
        Caption=TEXT("01    /    Field guide");
        Add(Label(TEXT("The seed lab is south of the fields. Look for its red hatch."),14,Leaf));
        Add(Label(TEXT("Use E at caches by the water tank, north gate and overpass."),14));
        Add(Label(TEXT("LMB   Select        RMB / E   Use")));
        Add(Label(TEXT("Pump the well, then select a bed to water it.")));
        Add(Label(TEXT("Sell crops or buy water at Trade. Restock at midnight."),14));
        Add(Label(TEXT("Check Hazards, then repair damage or assign a crew."),14));
        Add(Label(TEXT("B   Place shelter        U   Add greenhouse")));
        Add(Label(TEXT("V   Explore        WASD   Move        Wheel   Zoom")));
        Add(Label(TEXT("F   First person     LMB   Use / attack     RMB   Use / aim"),15));
        Add(Label(TEXT("Middle click   Field kit    LMB   Choose    RMB   Close"),14,Amber));
        Add(Label(TEXT("On foot    1-4 / Wheel   Switch weapons    R   Reload    M   Heal"),14,Amber));
        Add(Label(TEXT("Space   Jump    Shift   Sprint    J   Jetpack"),14,Amber));
        Add(Label(TEXT("Low wall    W + Space or RMB to vault"),14,Mist));
        Add(Label(TEXT("Flight    Space Rise    Ctrl Descend    Shift Boost    J Off"),14,Mist));
        Add(Label(TEXT("1-5 / Wheel    Gear    8 / 16 / 30 / 55 / 90 m/s"),14,Mist));
        Add(Label(TEXT("Truck 06 at south gate (classic north). G / RMB when stopped."),14,Amber));
        Add(Label(TEXT("W / S   Drive    A / D   Steer    Space   Brake    F   View"),14,Mist));
        Add(Label(TEXT("Warehouse left for more storage, cabin right to rest."),14,Mist));
        Add(Label(TEXT("South on 04 to Old Basin. RMB / E on gates, valves, altars."),14,Amber));
        Add(Label(TEXT("I   Storage        Esc   Close / cancel")));
    }
    if (Page=="Build")
    {
        Caption=TEXT("06    /    Construction");
        Add(Label(Total,15,Mist));
        Add(Button(TEXT("Shelter    /    4 timber    Place"),"Place",true));
        Add(Button(TEXT("Shelter    /    Crew build"),"Contract"));
        Add(Button(TEXT("Greenhouse    /    3 timber    Install"),"Upgrade"));
        Add(Label(TEXT("See results in orange. RMB cancels placement."),14,Mist));
    }
    if (Page=="Trade")
    {
        Caption=TEXT("11    /    Greyline Trade");
        auto* Market=GetWorld()->GetSubsystem<UTradeSubsystem>();
        const bool Online=Market && Account && ATradeStation::Find(GetWorld());
        const auto Offers=Online?Market->GetOffers():TArray<FTradeOffer>();
        if (Offers.IsEmpty())
        {
            if (Listings.IsEmpty()) Add(Label(TEXT("Post offline    /    No offers"),16,Mist));
            for (const auto& Item:Listings) Add(Plate(Label(Item.ToString()),Umber));
        }
        else
        {
            Add(Pair(Label(FString::Printf(TEXT("Funds   %d"),Account->GetBalance()),19,Amber),
                     Label(FString::Printf(TEXT("Storage   %d / %d     ·     Restocks at midnight"),
                         Stock->GetUsedCapacity(),Stock->GetCapacity()),14,Mist)));
            auto Lots=SNew(SHorizontalBox);
            for (int32 Size : {1,3,5})
                Row(Lots,Button(FString::Printf(TEXT("× %d"),Size),FName(*FString::Printf(TEXT("Lot%d"),Size)),LotSize==Size));
            Add(Pair(Label(TEXT("Quantity    /    Buttons show total cost"),14,Mist),Lots));
            Add(Label(Message.IsEmpty()?TEXT("Sell stored crops. Purchased water goes straight to storage."):Message,14,Message.IsEmpty()?Mist:Amber));
            for (const FTradeOffer& Offer:Offers)
            {
                auto Actions=SNew(SHorizontalBox);
                auto Action=[&](bool Buy,int32 Price)
                {
                    const FString TotalPrice=FString::Printf(TEXT("%s  %lld"),Buy?TEXT("Buy"):TEXT("Sell"),
                        static_cast<int64>(LotSize)*Price);
                    const FName Id(*(FString(Buy?TEXT("Buy_"):TEXT("Sell_"))+Offer.ResourceId.ToString()));
                    Row(Actions,SNew(SBox).WidthOverride(108)[Button(TotalPrice,Id,!Buy)]);
                };
                if (Offer.BuyPrice>0) Action(true,Offer.BuyPrice);
                if (Offer.bAcceptSales) Action(false,Offer.SellPrice);
                auto Info=SNew(SVerticalBox);
                Info->AddSlot().AutoHeight()[Label(Offer.DisplayName.ToString(),16)];
                Info->AddSlot().AutoHeight()[Label(FString::Printf(TEXT("Owned %d     Post %d     %s"),
                    Offer.OwnedQuantity,Offer.RemainingStock,Offer.BuyPrice==0?TEXT("Sell only"):
                    Offer.bAcceptSales?TEXT("Buy / sell"):TEXT("Buy only")),13,Mist)];
                Add(Plate(Pair(Info,Actions),Recess,8));
            }
        }
    }
    if (Page=="Defense" && Hazards)
    {
        Caption=TEXT("12    /    Hazard protection");
        auto Status=Label(Advisory,16,Active?Amber:Leaf);
        if (Active)
        {
            // Don't rebuild the scrolling list while a player is clicking repair.
            Status->SetText(TAttribute<FText>::CreateLambda([Weak=TWeakObjectPtr<UFarmDisasterSubsystem>(Hazards)]()
            {
                if (!Weak.IsValid()) return FText::GetEmpty();
                return FText::FromString(FString::Printf(TEXT("%s active    /    %d min left"),
                    Greyline::HazardTitle(Weak->GetActiveType()),Weak->GetMinutesLeft()));
            }));
        }
        Add(Pair(Status,Label(FString::Printf(TEXT("Timber   %d"),Stock->GetQuantity("Wood")),15)));
        const TCHAR* Advice=Risk=="AcidRain"?TEXT("Greenhouses block acid rain. Shelters reduce nearby damage."):
            Risk=="Sandstorm"?TEXT("Shelters block sandstorms. Greenhouses protect beds."):
            Risk=="Radiation"?TEXT("Radiation slows growth. Shelters and greenhouses reduce its effects."):
            TEXT("Damaged facilities need repairs.");
        Add(Label(Advice,14,Mist));
        Add(Label(Message.IsEmpty()?TEXT("1 timber repairs up to 40 durability."):Message,14,Amber));
        auto FacilityRow=[&](AActor* Facility,const FString& Name)
        {
            const float Hp=Hazards->GetDurability(Facility);
            if (Hp<0) return;
            const FLinearColor Color=Hp>=100?Leaf:Hp>30?Amber:FLinearColor(1.f,.24f,.16f);
            TSharedRef<SHorizontalBox> Line=SNew(SHorizontalBox);
            auto Cell=[&](float Width,TSharedRef<SWidget> Content)
            {
                Line->AddSlot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(Width)[Content]];
            };
            Cell(108,Label(Name,15));
            Cell(148,Label(Protection(*Hazards,Facility,Risk),14,Mist));
            Cell(69,Label(Hp>0?FString::Printf(TEXT("%.0f"),Hp):FString(TEXT("Offline")),15,Color));
            Line->AddSlot().FillWidth(1).VAlign(VAlign_Center).Padding(0,0,18,0)
                [SNew(SBox).HeightOverride(7)[SNew(SProgressBar).Style(&Gauge()).Percent(Hp/100.f).FillColorAndOpacity(Color)]];
            Cell(89,SNew(SButton).ButtonStyle(&KeyStyle()).IsFocusable(false).ContentPadding(FMargin(8,5))
                .IsEnabled(Hp<100).HAlign(HAlign_Center).ButtonColorAndOpacity(Hp<100?Amber:Umber)
                .OnClicked_Lambda([Weak=TWeakObjectPtr<UFarmTerminal>(this),Item=TWeakObjectPtr<AActor>(Facility)]()
                {
                    if (Weak.IsValid() && Weak->GetPage()=="Defense") Weak->RepairFacility(Item.Get());
                    return FReply::Handled();
                })[Label(Hp<100?TEXT("Repair"):TEXT("Intact"),14,Hp<100?Ink:Leaf)]);
            Add(Plate(Line,Recess,6));
        };
        TArray<APlantBed*> Beds;
        for (TActorIterator<APlantBed> It(GetWorld()); It; ++It) Beds.Add(*It);
        Beds.Sort([](const APlantBed& A,const APlantBed& B){ return A.BedID<B.BedID; });
        for (auto* B:Beds) FacilityRow(B,FString::Printf(TEXT("Bed %02d"),B->BedID));
        for (TActorIterator<AHandPump> It(GetWorld()); It; ++It) FacilityRow(*It,TEXT("Well"));
        int32 Number=0;
        for (TActorIterator<AFarmBuilding> It(GetWorld()); It; ++It)
            FacilityRow(*It,FString::Printf(TEXT("Shelter %02d"),++Number));
        Add(Button(TEXT("Buy supplies"),"Trade"));
    }
    if (Page=="Inspect")
    {
        const float Hp=Hazards?Hazards->GetDurability(Target.Get()):-1.f;
        if (Hp>=0)
        {
            Meter(TEXT("Durability"),Hp,100,Hp<100?Amber:Leaf);
            if (!Risk.IsNone())
                Add(Pair(Label(HazardTitle(Risk),14,Mist),Label(Protection(*Hazards,Target.Get(),Risk),14,Leaf)));
            if (Hp<100) Add(Button(TEXT("Repair    /    1 timber    +40"),"Repair",Hp<=0));
        }
        if (Target.IsValid() && Target->IsA<AFarmBuilding>())
        {
            Caption=TEXT("06    /    Shelter");
            Add(Label(Hp>0?TEXT("Protects nearby beds and wells"):TEXT("Repair to restore protection"),14,Mist));
            Add(Button(TEXT("View protection"),"Defense"));
        }
        if (auto* P=Cast<AHandPump>(Target.Get()))
        {
            Caption=TEXT("02    /    Pump well");
            Meter(TEXT("Well reserve"),P->GetCurrentWater(),P->GetMaxWater(),Blue);
            if (P->GetDurability()<=0) Add(Label(TEXT("Broken"),16,Amber));
            else Add(Button(TEXT("Pump    E"),"Press",true));
            Add(Label(TEXT("Select a bed to water it"),14,Mist));
        }
        if (auto* B=Cast<APlantBed>(Target.Get()))
        {
            Caption=FString::Printf(TEXT("%02d    /    Planting bed"),B->BedID);
            if (!B->IsOperational())
                Add(Label(TEXT("Bed offline. Repair first."),15,Amber));
            else if (auto* Plant=B->CurrentPlant.Get())
            {
                Add(Label(Stock->ResourceLabel(Plant->GetConfig().HarvestItemId),20,Leaf));
                Meter(Plant->IsMature()?TEXT("Ripe"):TEXT("Growth"),Plant->GetProgress()*100,100,Leaf);
                if (Plant->IsMature()) Add(Button(TEXT("Harvest    E"),"Collect",true));
            }
            else
            {
                Add(Button(TEXT("Plant    /    Carrot"),"Carrot"));
                Add(Button(TEXT("Plant    /    Cabbage"),"Cabbage"));
                for (const auto& Crop:ASeedLab::Crops)
                    if (ASeedLab::Unlocked(GetWorld(),Crop.Row))
                        Add(Button(FString(TEXT("Plant    /    "))+Crop.Name,Crop.Row));
            }
            Meter(TEXT("Moisture"),B->GetMoisture(),B->MaxMoisture,Blue);
            Meter(TEXT("Fertility   ·   ")+B->GetSoilQualityText().ToString(),B->GetSoilFertility(),100,Leaf);
            Add(Label(FString::Printf(TEXT("%.0f °C     Rad %.0f     Tox %.0f"),B->Temperature,B->RadiationLevel,B->Toxicity),14,Mist));
            if (B->IsOperational())
            {
                Add(Button(TEXT("Well water    /    Up to 25"),"Irrigate"));
                if (Stock->GetQuantity("Water")>0) Add(Button(TEXT("1 stored water    /    Up to 25"),"StoredWater"));
                if (!B->FindComponentByClass<UGreenhouseCoverComponent>()) Add(Button(TEXT("Greenhouse    /    3 timber"),"Upgrade"));
                else Add(Label(TEXT("Greenhouse fitted"),14,Leaf));
            }
            Add(Button(TEXT("Assign crew"),"Crew",true));
        }
    }
    if (Modal() && Page!="Summary" && Page!="Trade" && Page!="Defense" && !Message.IsEmpty()) Add(Label(Message,14,Amber));
    auto Panel=SNew(SVerticalBox);
    if (Page=="Summary") Panel->AddSlot().AutoHeight()[Label(Caption,20,Amber)];
    else Panel->AddSlot().AutoHeight()[Pair(Label(Caption,20,Amber),Button(TEXT("Close"),"Close"))];
    Panel->AddSlot().AutoHeight().Padding(0,12)[SNew(SBox).HeightOverride(2)[Plate(SNullWidget::NullWidget,Umber,0)]];
    Panel->AddSlot().AutoHeight()[SNew(SBox).MaxDesiredHeight(620)[SNew(SScrollBox)+SScrollBox::Slot()[List]]];
    const float Width=Page=="Wildlife"?1100:(Page=="Defense" || Page=="Trade")?700:Modal()?668:438;
    Put(Modal()?HAlign_Center:HAlign_Right,VAlign_Center,FMargin(24,80),
        SNew(SBox).WidthOverride(Width)[Plate(Panel,Ink,22)]);
}
