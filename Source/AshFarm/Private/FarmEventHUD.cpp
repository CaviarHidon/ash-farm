#include "FarmEventHUD.h"
#include "FarmPlayerController.h"
#include "FarmTerminal.h"
#include "ExpeditionLoadout.h"
#include "CityInfected.h"
#include "GameFramework/Pawn.h"

#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FarmEventSubsystem.h"
#include "HandPump.h"
#include "PlantBase.h"
#include "PlantBed.h"
#include "TimerManager.h"

void AFarmEventHUD::BeginPlay()
{
    Super::BeginPlay();
    OpenHints();
}

void AFarmEventHUD::EndPlay(const EEndPlayReason::Type Reason)
{
    CloseHints();
    Super::EndPlay(Reason);
}

void AFarmEventHUD::OpenHints()
{
    UWorld* World = GetWorld();
    if (bHintsOpen || !World || !World->IsGameWorld() || IsActorBeingDestroyed()) return;
    UFarmEventSubsystem* Bus = World->GetSubsystem<UFarmEventSubsystem>();
    if (!Bus) return;
    MatureChannel = Bus->GetChannel(FarmEvents::CropMatured());
    WaterChannel = Bus->GetChannel(FarmEvents::PumpWaterChanged());
    if (!MatureChannel.IsValid() || !WaterChannel.IsValid()) return;
    MatureChannel->OnEvent.AddUniqueDynamic(this, &AFarmEventHUD::OnMature);
    WaterChannel->OnEvent.AddUniqueDynamic(this, &AFarmEventHUD::OnWaterChanged);
    bHintsOpen = true;
    ReadSnapshot();
    // A HUD can start before the placed wells have applied their configured initial water.
    if (!World->HasBegunPlay())
    {
        InitialSnapshotTimer = GetWorldTimerManager().SetTimerForNextTick(this, &AFarmEventHUD::ReadSnapshot);
    }
}

void AFarmEventHUD::CloseHints()
{
    if (MatureChannel.IsValid()) MatureChannel->OnEvent.RemoveDynamic(this, &AFarmEventHUD::OnMature);
    if (WaterChannel.IsValid()) WaterChannel->OnEvent.RemoveDynamic(this, &AFarmEventHUD::OnWaterChanged);
    MatureChannel.Reset();
    WaterChannel.Reset();
    for (const auto& Entry : WaterByPump)
    {
        if (AHandPump* Pump = Entry.Key.Get())
        {
            Pump->OnDestroyed.RemoveDynamic(this, &AFarmEventHUD::OnPumpDestroyed);
        }
    }
    WaterByPump.Reset();
    if (GetWorld())
    {
        GetWorldTimerManager().ClearTimer(InitialSnapshotTimer);
        GetWorldTimerManager().ClearTimer(MaturityTimer);
    }
    bHintsOpen = false;
    WaterText.Reset();
    MaturityText.Reset();
}

void AFarmEventHUD::ReadSnapshot()
{
    if (!bHintsOpen) return;
    for (TActorIterator<AHandPump> It(GetWorld()); It; ++It)
    {
        TrackPump(*It, It->GetCurrentWater());
    }
    FormatWaterText();
    TArray<FString> Beds;
    for (TActorIterator<APlantBed> It(GetWorld()); It; ++It)
    {
        if (IsValid(It->CurrentPlant) && It->CurrentPlant->IsMature())
        {
            Beds.Add(FString::Printf(TEXT("%d (%s)"), It->BedID, *It->CurrentPlant->GetYield().CropRow.ToString()));
        }
    }
    if (!Beds.IsEmpty())
    {
        Beds.Sort();
        ShowMaturityText(FString::Printf(TEXT("Ready to harvest  %s"), *FString::Join(Beds, TEXT(", "))));
    }
}

void AFarmEventHUD::TrackPump(AHandPump* Pump, double Water)
{
    Pump->OnDestroyed.AddUniqueDynamic(this, &AFarmEventHUD::OnPumpDestroyed);
    WaterByPump.Add(Pump, Water);
}

void AFarmEventHUD::FormatWaterText()
{
    TArray<FString> Wells;
    for (const auto& Entry : WaterByPump)
    {
        if (AHandPump* Pump = Entry.Key.Get())
        {
            Wells.Add(FString::Printf(TEXT("%s  %s"), *Pump->GetActorNameOrLabel(), *FString::SanitizeFloat(Entry.Value, 0)));
        }
    }
    Wells.Sort();
    WaterText = Wells.IsEmpty() ? FString() : FString::Printf(TEXT("Well reserves  %s"), *FString::Join(Wells, TEXT(", ")));
}

void AFarmEventHUD::OnPumpDestroyed(AActor* Actor)
{
    WaterByPump.Remove(CastChecked<AHandPump>(Actor));
    FormatWaterText();
}

void AFarmEventHUD::OnWaterChanged(const FFarmEvent& Event)
{
    AHandPump* Pump = Cast<AHandPump>(Event.Source);
    if (!bHintsOpen || !IsValid(Pump) || Pump->IsActorBeingDestroyed()) return;
    ++EventCount;
    TrackPump(Pump, Event.Value);
    FormatWaterText();
}

void AFarmEventHUD::OnMature(const FFarmEvent& Event)
{
    if (!bHintsOpen) return;
    ++EventCount;
    ShowMaturityText(FString::Printf(TEXT("Bed %d ready to harvest  %s"), Event.BedId, *Event.ItemId.ToString()));
}

void AFarmEventHUD::ShowMaturityText(FString Text)
{
    MaturityText = MoveTemp(Text);
    GetWorldTimerManager().SetTimer(MaturityTimer, this, &AFarmEventHUD::ClearMaturityText, 5.0f, false);
}

void AFarmEventHUD::ClearMaturityText()
{
    MaturityText.Reset();
}

void AFarmEventHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* PC=Cast<AFarmPlayerController>(GetOwningPlayerController());
    if (!Canvas || !PC || (PC->Terminal && (PC->Terminal->Modal() ||
        (!PC->IsKitOpen() && PC->Terminal->GetVisibility()==ESlateVisibility::Collapsed)))) return;
    const float W=Canvas->ClipX,H=Canvas->ClipY,X=W*.5f,Y=H*.5f;
    if (!PC->Exploring())
    {
        if (bHintsOpen)
        {
            DrawText(WaterText,FLinearColor::White,20.f,H-106.f);
            DrawText(MaturityText,FLinearColor::Yellow,20.f,H-82.f);
        }
        if (!PC->IsIncapacitated()) return;
    }
    const auto* Kit=PC->GetExpeditionLoadout();
    if (!Kit || PC->IsDriving() || PC->IsJetpackActive()) return;
    const FLinearColor Ink(.008f,.016f,.019f,.88f), Cream(.94f,.88f,.74f), Mint(.28f,.86f,.77f),
        Gold(1.f,.48f,.12f), Red(1.f,.16f,.08f), Quiet(.52f,.61f,.6f);
    const float S=FMath::Clamp(FMath::Min(W/1100.f,H/625.f),.75f,1.65f);
    auto* Font=GEngine->GetLargeFont();
    auto TextAt=[&](const FString& Str, float Left, float Top, FLinearColor Tint, float Size, bool Center=false)
    {
        Size*=1.24f;
        float Width,Height;
        GetTextSize(Str,Width,Height,Font,Size);
        DrawText(Str,Tint,Left-(Center?Width*.5f:0.f),Top-Height*.5f,Font,Size);
    };
    if (Kit->IsDowned())
    {
        DrawRect(FLinearColor(.04f,0.f,.002f,.65f),0,0,W,H);
        TextAt(TEXT("SIGNAL LOST"),X,Y-24*S,Red,1.25f*S,true);
        TextAt(FString::Printf(TEXT("Returning to base in %.1f s"),Kit->GetDownedRemaining()),X,Y+15*S,Cream,.81f*S,true);
        return;
    }
    if (Kit->GetDamageFlash()>0.f)
    {
        for (int32 I=0;I<12;++I)
        {
            const FLinearColor Hurt(.85f,.016f,0,.42f*Kit->GetDamageFlash()*(1.f-I/12.f));
            DrawRect(Hurt,0,I*3*S,W,3*S);
            DrawRect(Hurt,0,H-(I+1)*3*S,W,3*S);
        }
    }
    if (PC->IsKitOpen())
    {
        DrawRect(FLinearColor(.001f,.007f,.009f,.62f),0,0,W,H);
        const TCHAR* Labels[]={TEXT("Field knife"),TEXT("Carbine"),TEXT("Rocket launcher"),
            TEXT("Laser cannon"),TEXT("Reload"),TEXT("Use medkit")};
        const TCHAR* Keys[]={TEXT("1"),TEXT("2"),TEXT("3"),TEXT("4"),TEXT("R"),TEXT("H")};
        const int32 Hover=PC->HoveredKitSlot();
        float Unit;
        PC->KitTile(0,W,H,Unit);
        TextAt(TEXT("FIELD KIT"),X,Y-110*Unit,Cream,1.05f*Unit,true);
        for (int32 I=0;I<6;++I)
        {
            const auto Tile=PC->KitTile(I,W,H,Unit);
            const bool Equipped=I==static_cast<int32>(Kit->GetWeapon());
            const bool Ready=I<4 ? Kit->Owns(static_cast<EFieldWeapon>(I)) :
                I==4 ? Kit->GetReserve()>0 && Kit->GetMagazine()<Kit->GetCapacity() && !Kit->IsReloading() :
                Kit->GetMedkits()>0 && Kit->GetHealth()<100.f && !Kit->IsReloading();
            const auto Tint=!Ready?Quiet:I==Hover?Gold:Equipped?Mint:Cream;
            DrawRect(I==Hover?FLinearColor(.055f,.092f,.094f):Ink,Tile.X-87*Unit,Tile.Y-35*Unit,174*Unit,70*Unit);
            DrawRect(Tint,Tile.X-87*Unit,Tile.Y-35*Unit,3*Unit,70*Unit);
            const FString Title=FString::Printf(TEXT("%s   %s"),Keys[I],Labels[I]);
            TextAt(Title,Tile.X-74*Unit,Tile.Y-10*Unit,Tint,.76f*Unit);
            const FString State=I==5 ? FString::Printf(TEXT("%d kits   /   +40 HP"),Kit->GetMedkits()) :
                I==4 ? Kit->GetWeaponName() : !Ready ? TEXT("Find armory crate") :
                Equipped ? TEXT("Equipped") : TEXT("Equip");
            TextAt(State,Tile.X-74*Unit,Tile.Y+13*Unit,Quiet,.64f*Unit);
        }
        TextAt(FString::Printf(TEXT("PACK     Water  %d     Timber  %d     Scrap  %d     Trophies  %d"),
            Kit->GetCarryQuantity("Water"),Kit->GetCarryQuantity("Wood"),Kit->GetCarryQuantity("Scrap"),
            Kit->GetCarryQuantity("Maw_Trophy")),X,Y+105*Unit,Mint,.72f*Unit,true);
        TextAt(TEXT("LMB   Choose       RMB   Close"),X,Y+136*Unit,Cream,.68f*Unit,true);
        return;
    }
    if (!PC->HasFieldControl()) return;
    if (const auto* City=ACityInfectedDirector::Find(GetWorld()); City && City->GetActiveCount())
    {
        const FString Warning=City->GetWarning();
        if (!Warning.IsEmpty())
        {
            DrawRect(Ink,X-190*S,61*S,380*S,31*S);
            DrawRect(Red,X-190*S,61*S,4*S,31*S);
            TextAt(Warning,X,76*S,Gold,.76f*S,true);
        }
        FVector Eye;
        FRotator Aim;
        PC->GetPlayerViewPoint(Eye,Aim);
        FHitResult Contact;
        FCollisionQueryParams Ray(SCENE_QUERY_STAT(InfectedSight),false,PC->GetPawn());
        GetWorld()->LineTraceSingleByChannel(Contact,Eye,Eye+Aim.Vector()*11000.,ECC_Visibility,Ray);
        if (const auto* Enemy=Cast<ACityInfected>(Contact.GetActor()); Enemy && !Enemy->IsDead())
        {
            const auto Name=Enemy->GetVariant().ToString().ToUpper();
            DrawRect(Ink,X-75*S,Y-81*S,150*S,28*S);
            TextAt(FString::Printf(TEXT("%s    %d m"),*Name,FMath::RoundToInt(Contact.Distance/100.f)),
                X,Y-69*S,Cream,.71f*S,true);
            DrawRect(Red,X-75*S,Y-56*S,150*S*Enemy->GetHealth()/FMath::Max(1.f,Enemy->GetMaxHealth()),3*S);
        }
    }
    const bool Blade=Kit->GetWeapon()==EFieldWeapon::Knife;
    const bool Beam=Kit->GetWeapon()==EFieldWeapon::Laser;
    const bool Hot=Beam && Kit->IsOverheated();
    const float HP=Kit->GetHealth();
    const float Bottom=H-24*S;
    const float L=25*S,R=W-251*S;
    const auto Pulse=HP<=30?Red:Mint;
    DrawRect(Ink,L,Bottom-54*S,190*S,54*S);
    DrawRect(Pulse,L+13*S,Bottom-37*S,12*S,4*S);
    DrawRect(Pulse,L+17*S,Bottom-41*S,4*S,12*S);
    TextAt(FString::Printf(TEXT("%03d"),FMath::CeilToInt(HP)),L+34*S,Bottom-35*S,Cream,1.f*S);
    TextAt(FString::Printf(TEXT("M   MED  %d"),Kit->GetMedkits()),L+97*S,Bottom-35*S,Quiet,.74f*S);
    for (int32 I=0;I<10;++I)
    {
        const float Bar=L+(13+I*16.6f)*S;
        DrawRect(FLinearColor(.09f,.12f,.12f),Bar,Bottom-15*S,14*S,5*S);
        DrawRect(Pulse,Bar,Bottom-15*S,14*S*FMath::Clamp(HP*.1f-I,0.f,1.f),5*S);
    }
    DrawRect(Ink,R,Bottom-54*S,226*S,54*S);
    DrawRect(Hot?Red:Gold,R,Bottom-54*S,3*S,54*S);
    const FString Readout=Blade ? TEXT("MELEE") : Beam ? FString::Printf(TEXT("%d%%"),FMath::RoundToInt(Kit->GetHeat()*100.f))
        : FString::Printf(TEXT("%02d / %02d"),Kit->GetMagazine(),Kit->GetReserve());
    TextAt(Kit->GetWeaponName().ToUpper(),R+13*S,Bottom-36*S,Cream,.74f*S);
    TextAt(Readout,R+182*S,Bottom-36*S,Hot?Red:Gold,.83f*S,true);
    if (Kit->IsReloading() || Beam)
    {
        DrawRect(Quiet,R+13*S,Bottom-14*S,200*S,3*S);
        DrawRect(Hot?Red:Mint,R+13*S,Bottom-14*S,200*S*(Kit->IsReloading()?Kit->GetReloadProgress():Kit->GetHeat()),3*S);
    }
    else TextAt(PC->IsFirstPerson()?TEXT("MMB   KIT     /     WHEEL   SWAP"):TEXT("1 - 4   SWAP       R   RELOAD"),
        R+13*S,Bottom-14*S,Quiet,.61f*S);
    const auto Hint=PC->InteractionHint();
    const auto Cross=Kit->GetHitFlash()>0?Gold:Hint.IsNone()?Cream:Mint;
    DrawRect(Cross,X-1.4f*S,Y-1.4f*S,2.8f*S,2.8f*S);
    const float Gap=(6.f+Kit->GetHitFlash()*6.f)*(1.f-PC->AimFraction());
    for (int32 A : {-1,1})
    {
        if (Gap>1)
        {
            DrawLine(X+A*Gap*S,Y,X+A*(Gap+4)*S,Y,Cross,1.35f*S);
            DrawLine(X,Y+A*Gap*S,X,Y+A*(Gap+4)*S,Cross,1.35f*S);
        }
        if (Kit->GetHitFlash()>0)
            for (int32 B : {-1,1}) DrawLine(X+A*6*S,Y+B*6*S,X+A*12*S,Y+B*12*S,Gold,2*S);
    }
    FString Tip;
    if (!Hint.IsNone())
    {
        const TCHAR* Action=Hint=="Armory"?TEXT("Collect armory kit"):Hint=="Supply"?TEXT("Search cache"):
            Hint=="Lab"?TEXT("Analyze seeds"):Hint=="Hatch"?TEXT("Deliver samples"):Hint=="Sample"?TEXT("Collect sample"):
            Hint=="Annex"?TEXT("Warehouse console"):Hint=="Dwelling"?TEXT("Bedside console"):
            Hint=="Basin"?TEXT("Operate"):Hint=="Store"?TEXT("Deposit pack"):TEXT("Inspect");
        Tip=Hint=="Empty" ? TEXT("Cache depleted") : FString::Printf(TEXT("LMB    %s"),Action);
        if (Hint=="BreakWindow") Tip=TEXT("H    Break glass");
        if (Hint=="Restock") Tip=TEXT("Armory restocking");
        if (Hint=="Vault") Tip=TEXT("RMB    Vault    /    W + Space");
    }
    else if (PC->IsFirstPerson() && PC->CanEnterRover()) Tip=TEXT("RMB   Board Truck 06");
    else if (Hot) Tip=TEXT("Overheated   /   Cooling");
    else if (Kit->IsReloading()) Tip=TEXT("Reloading");
    else if (!Blade && !Beam && !Kit->GetMagazine()) Tip=Kit->GetReserve()?TEXT("R    Reload"):TEXT("Out of ammo");
    if (!Tip.IsEmpty())
    {
        DrawRect(Ink,X-111*S,Y+28*S,222*S,27*S);
        TextAt(Tip,X,Y+41*S,Hot?Red:Cream,.77f*S,true);
    }
}
