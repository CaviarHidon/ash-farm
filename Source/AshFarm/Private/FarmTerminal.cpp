#include "FarmTerminal.h"
#include "FarmSeason.h"
#include "FarmGameMode.h"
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

void UFarmTerminal::NativeConstruct()
{
    Super::NativeConstruct();
    SetIsFocusable(true);
    SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    ConsoleSurface->SetContent(SAssignNew(Surface,SOverlay).Visibility(EVisibility::SelfHitTestInvisible));
    Bind(true);
    if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>()) D->Changed.AddUObject(this,&UFarmTerminal::Refresh);
    if (auto* S=GetWorld()->GetGameState<AFarmSeason>()) S->Changed.AddUObject(this,&UFarmTerminal::SyncSeason);
    if (auto* L=GetOwningPlayer()->GetPlayerState<AFarmLedger>()) L->Changed.AddUObject(this,&UFarmTerminal::Refresh);
    Refresh();
}

void UFarmTerminal::NativeDestruct()
{
    Bind(false);
    if (GetWorld())
        if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>()) D->Changed.RemoveAll(this);
    if (GetWorld())
        if (auto* S=GetWorld()->GetGameState<AFarmSeason>()) S->Changed.RemoveAll(this);
    if (GetOwningPlayer())
        if (auto* L=GetOwningPlayer()->GetPlayerState<AFarmLedger>()) L->Changed.RemoveAll(this);
    if (auto* Bed=Cast<APlantBed>(Target.Get())) Bed->OnDisplayChanged.RemoveAll(this);
    if (Target.IsValid()) Target->OnDestroyed.RemoveDynamic(this,&UFarmTerminal::Lost);
    if (GetWorld()) GetWorld()->GetTimerManager().ClearTimer(Dismiss);
    Surface.Reset();
    Super::NativeDestruct();
}

void UFarmTerminal::Bind(bool bEnable)
{
    auto* Bus = GetWorld() ? GetWorld()->GetSubsystem<UFarmEventSubsystem>() : nullptr;
    if (!Bus) return;
    using namespace FarmEvents;
    for (auto Tag : {CropMatured(),PumpWaterChanged(),PumpWaterLow(),PumpDurabilityChanged(),PumpDurabilityLow(),
                     PumpBroken(),StockChanged(),StockLow(),CapacityChanged()})
        if (auto* C = Bus->GetChannel(Tag))
        {
            if (bEnable) C->OnEvent.AddUniqueDynamic(this,&UFarmTerminal::OnChange);
            else C->OnEvent.RemoveDynamic(this,&UFarmTerminal::OnChange);
        }
}

void UFarmTerminal::OnChange(const FFarmEvent& E)
{
    using namespace FarmEvents;
    if (E.Tag==CropMatured()) Notify(FString::Printf(TEXT("收获就绪    /    %02d 号种植床"),E.BedId));
    else if (E.Tag==PumpBroken()) Notify(TEXT("手压井损坏    /    请停止取水"));
    else if (E.Tag==PumpWaterLow()) Notify(TEXT("低水位    /    手压井需要补水"));
    else if (E.Tag==PumpDurabilityLow()) Notify(TEXT("手压井耐久偏低"));
    else if (E.Tag==StockLow()) Notify(FString::Printf(TEXT("库存预警    /    %s   %.0f"),*E.ItemId.ToString(),E.Value));
    else Refresh();
}

void UFarmTerminal::Notify(const FString& Text)
{
    Message=Text;
    GetWorld()->GetTimerManager().SetTimer(Dismiss,this,&UFarmTerminal::ClearMessage,5.f);
    Refresh();
}
void UFarmTerminal::SyncSeason()
{
    auto* S=GetWorld()->GetGameState<AFarmSeason>();
    auto* M=GetWorld()->GetAuthGameMode<AFarmGameMode>();
    if (S && !S->Result.IsNone()) Show("Summary");
    else if (M && !M->GetRate()) Show("Pause");
    else if (Page=="Pause") Show(NAME_None);
    else if (!Modal() && !FSlateApplication::Get().GetPressedMouseButtons().Num()) Refresh();
}

void UFarmTerminal::ClearMessage() { Message.Reset(); Refresh(); }
void UFarmTerminal::SetTradeOffers(const TArray<FText>& Offers) { Listings=Offers; Refresh(); }

void UFarmTerminal::SelectionChanged()
{
    if (auto* Bed=Cast<APlantBed>(Target.Get())) Bed->OnDisplayChanged.RemoveAll(this);
    if (Target.IsValid()) Target->OnDestroyed.RemoveDynamic(this,&UFarmTerminal::Lost);
    Target=GetOwningPlayer<AFarmPlayerController>()->GetSelectedFarmActor();
    if (auto* Bed=Cast<APlantBed>(Target.Get())) Bed->OnDisplayChanged.AddUObject(this,&UFarmTerminal::Refresh);
    if (Target.IsValid()) Target->OnDestroyed.AddUniqueDynamic(this,&UFarmTerminal::Lost);
    Show(!Target.IsValid()? NAME_None : FName(Target->IsA<APlantBed>() || Target->IsA<AHandPump>() ? TEXT("Inspect") : TEXT("Stock")));
}

void UFarmTerminal::Lost(AActor*)
{
    Target.Reset();
    Show(NAME_None);
}

void UFarmTerminal::Show(FName Next)
{
    const bool WasModal=Modal();
    Page=Next;
    auto* PC=GetOwningPlayer<AFarmPlayerController>();
    if (Modal())
    {
        PC->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(TakeWidget()));
        SetKeyboardFocus();
    }
    else if (WasModal) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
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
    if (A=="TestInventoryClick")
    {
        TFunction<TSharedPtr<SWidget>(TSharedPtr<SWidget>)> FindKey;
        FindKey=[&](TSharedPtr<SWidget> Node)->TSharedPtr<SWidget>
        {
            if (Node->GetTag()=="GreylineInventory") return Node;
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
    if (auto* D=GetWorld()->GetSubsystem<UFarmDispatch>())
    {
        if (A=="Crew") { ClearMessage(); Show("Crew"); return; }
        const auto Op=A.ToString();
        if (Op.StartsWith(TEXT("Job")))
        {
            if (!D->Submit(FName(*Op.Mid(3)),Bed,FVector::ZeroVector)) Notify(TEXT("工位忙或条件不足"));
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
        if (A=="Contract") { Show(NAME_None); PC->BeginPlacement(true); Notify(TEXT("选择工地    /    确认后派工")); return; }
    }
    if (A=="Close") { Show(NAME_None); ClearMessage(); }
    else if (A=="Stock" || A=="Build" || A=="Trade" || A=="Help") Show(A);
    else if (A=="All" || A=="Seed" || A=="Harvest" || A=="Material" || A=="Water")
    {
        Filter=A=="All"?NAME_None:A;
        Refresh();
    }
    else if (A=="Place")
    {
        Show(NAME_None);
        PC->BeginPlacement();
        Notify(TEXT("选择空地放置庇护所    /    右键取消"));
    }
    else if (A=="Upgrade") Notify(PC->UpgradeSelectedBed()?TEXT("温室安装成功"):TEXT("请选择未升级的床位并备好 3 木材"));
    else if (A=="Press" && Pump)
    {
        const float Added=Pump->PressPump();
        Notify(Added>0?FString::Printf(TEXT("储水增加    +%.0f"),Added):FString(Pump->GetDurability()<=0?TEXT("水井损坏"):TEXT("储水已满")));
    }
    else if (A=="Collect" && Bed) Notify(Bed->HarvestToWarehouse()?TEXT("收获已入库"):TEXT("未成熟或仓库空间不足"));
    else if ((A=="Carrot" || A=="Cabbage") && Bed) Notify(Bed->PlantSeed(A)?TEXT("已播种"):TEXT("请检查种子与床位"));
    else if (A=="Irrigate" && Bed)
    {
        AHandPump* Well=nullptr;
        for (TActorIterator<AHandPump> It(GetWorld());It;++It)
            if (It->GetDurability()>0 && It->GetCurrentWater()>0 && (!Well || It->GetDistanceTo(Bed)<Well->GetDistanceTo(Bed))) Well=*It;
        float Amount=Well?Well->WaterBed(Bed,25):0;
        Notify(Amount>0?FString::Printf(TEXT("实际浇水    +%.1f"),Amount):FString(TEXT("请检查水井及土壤容量")));
    }
}

namespace Greyline
{
    const FLinearColor Ink=FColor::FromHex("142326F5");
    const FLinearColor Teal=FColor::FromHex("254246FF");
    const FLinearColor Cream=FColor::FromHex("F5ECD6FF");
    const FLinearColor Amber=FColor::FromHex("FFB353FF");
    const FLinearColor Mist=FColor::FromHex("A2C6C4FF");
    const FLinearColor Leaf=FColor::FromHex("A9DB87FF");
    const FLinearColor Blue=FColor::FromHex("75CEECFF");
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
            .SetBackgroundImage(FSlateColorBrush(Teal))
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
}

void UFarmTerminal::Refresh()
{
    using namespace Greyline;
    auto* PC=GetOwningPlayer<AFarmPlayerController>();
    auto* Dispatch=GetWorld()->GetSubsystem<UFarmDispatch>();
    auto* Bed=Cast<APlantBed>(Target.Get());
    auto* Stock=GetGameInstance()?GetGameInstance()->GetSubsystem<UAshFarmInventorySubsystem>():nullptr;
    if (!PC || !Stock || !Surface) return;
    Surface->ClearChildren();
    auto Button=[this](const FString& Title,FName Action,bool Highlight=false)
    {
        return SNew(SButton).Tag(Action=="Stock"?FName("GreylineInventory"):NAME_None).ButtonStyle(&KeyStyle()).IsFocusable(false).ContentPadding(FMargin(14,9))
            .ButtonColorAndOpacity(Highlight?Amber:Teal).HAlign(HAlign_Center)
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
    auto* Rules=GetWorld()->GetAuthGameMode<AFarmGameMode>();
    auto* Season=GetWorld()->GetGameState<AFarmSeason>();
    auto* Account=PC->GetPlayerState<AFarmLedger>();
    if (Rules && Season && Account)
    {
        const auto Clock=FString::Printf(TEXT("DAY   %02d       %02d:%02d       %s        资金   %d"),
            Season->Day,Season->Minute/60,Season->Minute%60,*Season->Weather,Account->GetBalance());
        auto Strip=SNew(SHorizontalBox);
        Row(Strip,Label(Clock+TEXT("     "),16));
        for (int32 Rate : {0,1,2,4})
            Row(Strip,Button(Rate?FString::Printf(TEXT("%d×"),Rate):FString(TEXT("暂停")),
                FName(*FString::Printf(TEXT("Rate%d"),Rate)),Rules->GetRate()==Rate));
        if (!PC->Exploring()) Put(HAlign_Center,VAlign_Top,FMargin(0,24),Plate(Strip,Ink,6));
        const auto Goal=FString::Printf(TEXT("复苏计划    /    %d 日内      收获  %d / %d      设施  %d / %d"),
            Rules->Deadline,Season->Harvested,Rules->TargetProduce,Season->Facilities,Rules->TargetFacilities);
        if (!PC->Exploring()) Put(HAlign_Left,VAlign_Top,FMargin(24,90,0,0),Plate(Label(Goal,14,Mist),Ink,10));
    }
    auto Logo=SNew(SHorizontalBox);
    Row(Logo,Plate(Label(TEXT(" 04 "),18,Ink),Amber,7));
    Row(Logo,Label(TEXT("   G R E Y L I N E     /    灰线保全站  "),15));
    Put(HAlign_Left,VAlign_Top,FMargin(24),Plate(Logo,Ink,6));
    const auto Total=FString::Printf(TEXT("仓储    %02d  /  %d       木材    %02d"),Stock->GetUsedCapacity(),Stock->GetCapacity(),Stock->GetQuantity("Wood"));
    if (!PC->Exploring())
    {
        Put(HAlign_Right,VAlign_Top,FMargin(24),Plate(Label(Total,16,Cream)));
        auto Bar=SNew(SHorizontalBox);
        Row(Bar,Button(TEXT("仓库    I"),"Stock"));
        Row(Bar,Button(TEXT("设施建造"),"Build"));
        Row(Bar,Button(TEXT("工人调度"),"Crew"));
        Row(Bar,Button(TEXT("交易站"),"Trade"));
        Row(Bar,Button(TEXT("操作指南"),"Help"));
        Put(HAlign_Center,VAlign_Bottom,FMargin(0,0,0,22),Plate(Bar,Ink,6));
    }
    if (!Modal() && Dispatch && Dispatch->Queue.Num() && !PC->Exploring())
        Put(HAlign_Left,VAlign_Top,FMargin(24,142,0,0),Plate(Label(FString::Printf(TEXT("农业组    /    %d 张工单"),Dispatch->Queue.Num()),14,Amber),Ink,10));
    if (!Modal() && !Message.IsEmpty()) Put(HAlign_Left,VAlign_Bottom,FMargin(24,0,0,94),Plate(Label(Message,15,Amber)));
    if (Page.IsNone()) return;
    if (Modal())
        Put(HAlign_Fill,VAlign_Fill,FMargin(0),Plate(SNullWidget::NullWidget,FLinearColor(0.01f,0.02f,0.025f,0.55f),0));
    auto List=SNew(SVerticalBox);
    auto Add=[List](TSharedRef<SWidget> W){List->AddSlot().AutoHeight().Padding(0,5)[W];};
    auto Meter=[&](FString Title,float N,float Max,FLinearColor C)
    {
        Add(Pair(Label(Title,14,Mist),Label(FString::Printf(TEXT("%.0f  /  %.0f"),N,Max),15)));
        Add(SNew(SBox).HeightOverride(7)[SNew(SProgressBar).Style(&Gauge()).Percent(Max>0?FMath::Clamp(N/Max,0.f,1.f):0.f).FillColorAndOpacity(C)]);
    };
    FString Caption;
    if (Page=="Stock")
    {
        Caption=TEXT("04    /    仓库登记台");
        Meter(TEXT("仓储容量"),Stock->GetUsedCapacity(),Stock->GetCapacity(),Amber);
        auto Tabs=SNew(SHorizontalBox);
        for (auto K : {FName("All"),FName("Seed"),FName("Harvest"),FName("Material"),FName("Water")})
            Row(Tabs,Button(K=="All"?TEXT("全部"):K=="Seed"?TEXT("种子"):K=="Harvest"?TEXT("农产"):K=="Material"?TEXT("建材"):TEXT("水"),K,Filter==K || (K=="All" && Filter.IsNone())));
        Add(Tabs);
        for (const auto& E:Stock->GetEntries(Filter,true))
        {
            const auto Name=E.DisplayName.IsEmpty()?E.ResourceId.ToString():E.DisplayName.ToString();
            const auto Mark=E.Category=="Seed"?TEXT("SEED"):E.Category=="Harvest"?TEXT("CROP"):E.Category=="Water"?TEXT("H2O"):TEXT("MAT");
            auto Tile=SNew(SHorizontalBox);
            Row(Tile,SNew(SBox).WidthOverride(65)[Label(Mark,12,E.Category=="Water"?Blue:Leaf)]);
            Row(Tile,Label(Name));
            Add(Plate(Pair(Tile,Label(FString::Printf(TEXT("×  %02d"),E.Quantity),16,E.Quantity?Cream:Mist)),Teal,10));
        }
        Add(Label(TEXT("仓库用水与井内储水独立计量"),13,Mist));
    }
    if ((Page=="Summary" || Page=="Pause") && Rules && Season)
    {
        Caption=Page=="Pause"?TEXT("09    /    暂停值班"):Season->Result=="Recovered"?TEXT("保全站复苏成功"):TEXT("期限已到    /    复苏未完成");
        Add(Label(FString::Printf(TEXT("DAY %02d     经营评分     %d"),Season->Day,Season->Score),20,Amber));
        Add(Label(FString::Printf(TEXT("收获 %d    设施 %d    工单 %d"),Season->Harvested,Season->Facilities,Season->Jobs)));
        if (Page=="Pause") Add(Button(TEXT("继续经营"),"Rate1",true));
        Add(Button(TEXT("重新开始    /    清空本局"),"Restart"));
    }
    if (Page=="Crew" && Dispatch)
    {
        Caption=TEXT("10    /    农业组调度");
        if (Dispatch->Crew.IsEmpty()) Add(Label(TEXT("正在等待农田导航就绪"),15,Amber));
        for (auto Weak:Dispatch->Crew)
        {
            if (auto* Worker=Weak.Get())
            {
                auto* Work=Worker->Work.Get();
                const auto Phase=Work->Phase;
                const TCHAR* Status=Phase=="Idle"?TEXT("待命"):Phase=="ToPump"?TEXT("前往水井"):
                    Phase=="ToSite"?TEXT("前往工位"):Phase=="Fill"?TEXT("取水"):Phase=="Work"?TEXT("作业中"):TEXT("返回");
                Add(Plate(Pair(Label(FString::Printf(TEXT("W-%02d      %s    /    携水 %.1f"),Worker->Number,Status,Work->Carried),15,Cream),
                    Button(TEXT("定位"),FName(*FString::Printf(TEXT("Locate%d"),Worker->Number)))),Teal,8));
                if (Phase=="Work" || Phase=="Fill") Meter(TEXT("进度"),100*Work->Elapsed/Work->Duration,100,Leaf);
            }
        }
        if (Bed && Dispatch->Queue.ContainsByPredicate([Bed](const auto& O){return O.Bed.Get()==Bed;}))
            Add(Label(FString::Printf(TEXT("%02d 号床已有工单    /    完成或取消后可派工"),Bed->BedID),14,Mist));
        else if (Bed)
        {
            Add(Label(FString::Printf(TEXT("向 %02d 号床派工"),Bed->BedID),15,Amber));
            auto Options=SNew(SHorizontalBox);
            for (FName K:{FName("Carrot"),FName("Cabbage"),FName("Irrigate"),FName("Collect"),FName("Upgrade")})
                if (Bed->AcceptsWork(K))
                    Row(Options,Button(UFarmDispatch::Title(K),FName(*(TEXT("Job")+K.ToString()))));
            Add(Options);
        }
        else Add(Label(TEXT("选中种植床后可派工。施工请在设施菜单中选址。"),14,Mist));
        if (!Dispatch->Last.IsEmpty()) Add(Label(Dispatch->Last,14,Amber));
        for (const auto& Order:Dispatch->Queue)
        {
            FString Who=Order.Assigned.IsValid()?FString::Printf(TEXT("W-%02d"),Order.Assigned->Number):FString(TEXT("等待"));
            FString Where=Order.Bed.IsValid()?FString::Printf(TEXT("%02d 号床"),Order.Bed->BedID):FString(TEXT("工地"));
            Add(Pair(Label(FString::Printf(TEXT("#%02d   %s   /   %s   /   %s"),Order.Id,*Who,*Where,*UFarmDispatch::Title(Order.Kind))),
                Button(TEXT("取消"),FName(*FString::Printf(TEXT("Cancel%d"),Order.Id)))));
        }
    }
    if (Page=="Help")
    {
        Caption=TEXT("01    /    值班指南");
        Add(Label(TEXT("左键   选择设施        E  /  右键   操作")));
        Add(Label(TEXT("先给井压水，再选中种植床浇水。")));
        Add(Label(TEXT("B   放置庇护所        U   安装温室")));
        Add(Label(TEXT("V   切换探索        WASD   移动        滚轮   缩放")));
        Add(Label(TEXT("I   仓库        Esc   关闭面板或取消放置")));
    }
    if (Page=="Build")
    {
        Caption=TEXT("06    /    设施建造");
        Add(Label(Total,15,Mist));
        Add(Button(TEXT("庇护所    /    4 木材      选择位置"),"Place",true));
        Add(Button(TEXT("庇护所    /    工人施工"),"Contract"));
        Add(Button(TEXT("温室罩    /    3 木材      安装到所选床位"),"Upgrade"));
        Add(Label(TEXT("橙色提示显示操作结果，右键取消选址。"),14,Mist));
    }
    if (Page=="Trade")
    {
        Caption=TEXT("07    /    交易站");
        if (Listings.IsEmpty()) Add(Label(TEXT("交易站离线    /    暂无报价"),16,Mist));
        for (const auto& Item:Listings) Add(Plate(Label(Item.ToString()),Teal));
    }
    if (Page=="Inspect")
    {
        if (auto* P=Cast<AHandPump>(Target.Get()))
        {
            Caption=TEXT("02    /    手压井");
            Meter(TEXT("井内储水"),P->GetCurrentWater(),P->GetMaxWater(),Blue);
            Meter(TEXT("设备耐久"),P->GetDurability(),100,Amber);
            if (P->GetDurability()<=0) Add(Label(TEXT("设备损坏"),16,Amber));
            else Add(Button(TEXT("执行压水    E"),"Press",true));
            Add(Label(TEXT("选中种植床即可浇水"),14,Mist));
        }
        if (auto* B=Cast<APlantBed>(Target.Get()))
        {
            Caption=FString::Printf(TEXT("%02d    /    种植床"),B->BedID);
            if (auto* Plant=B->CurrentPlant.Get())
            {
                Add(Label(Plant->GetConfig().DisplayName.ToString(),20,Leaf));
                Meter(Plant->IsMature()?TEXT("已成熟"):TEXT("生长进度"),Plant->GetProgress()*100,100,Leaf);
                if (Plant->IsMature()) Add(Button(TEXT("收获入库    E"),"Collect",true));
            }
            else
            {
                Add(Button(TEXT("播种    /    胡萝卜"),"Carrot"));
                Add(Button(TEXT("播种    /    卷心菜"),"Cabbage"));
            }
            Meter(TEXT("土壤湿度"),B->GetMoisture(),B->MaxMoisture,Blue);
            Meter(TEXT("肥力   ·   ")+B->GetSoilQualityText().ToString(),B->GetSoilFertility(),100,Leaf);
            Add(Label(FString::Printf(TEXT("温度 %.0f °C     辐射 %.0f     毒性 %.0f"),B->Temperature,B->RadiationLevel,B->Toxicity),14,Mist));
            Add(Button(TEXT("从水井浇水    /    最多 25"),"Irrigate"));
            if (!B->FindComponentByClass<UGreenhouseCoverComponent>()) Add(Button(TEXT("安装温室    /    3 木材"),"Upgrade"));
            else Add(Label(TEXT("温室已安装"),14,Leaf));
            Add(Button(TEXT("安排工人"),"Crew",true));
        }
    }
    if (Modal() && Page!="Summary" && !Message.IsEmpty()) Add(Label(Message,14,Amber));
    auto Panel=SNew(SVerticalBox);
    if (Page=="Summary") Panel->AddSlot().AutoHeight()[Label(Caption,20,Amber)];
    else Panel->AddSlot().AutoHeight()[Pair(Label(Caption,20,Amber),Button(TEXT("关闭"),"Close"))];
    Panel->AddSlot().AutoHeight().Padding(0,12)[SNew(SBox).HeightOverride(2)[Plate(SNullWidget::NullWidget,Teal,0)]];
    Panel->AddSlot().AutoHeight()[SNew(SBox).MaxDesiredHeight(620)[SNew(SScrollBox)+SScrollBox::Slot()[List]]];
    Put(Modal()?HAlign_Center:HAlign_Right,VAlign_Center,FMargin(24,80),
        SNew(SBox).WidthOverride(Modal()?540:350)[Plate(Panel,Ink,22)]);
}
