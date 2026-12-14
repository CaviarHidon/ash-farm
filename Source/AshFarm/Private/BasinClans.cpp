#include "BasinAnimal.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"

// Numbers are permanent journal tags. A clan's tag is the tag of its leader.
// The guide can be a second forager. It must have its own route and tick first.
void ABasinAnimal::Populate(UWorld* World)
{
    if (!World || !Census(World).IsEmpty()) return;
    TMap<int32,ABasinAnimal*> Residents;
    using FRoute=TArray<FVector>;
    auto Spawn=[&](FName Kind,int32 Id,int32 Clan,int32 Parent,bool Young,const FRoute& Route,float Start,float Scale)
    {
        auto* Head=Residents.FindRef(Clan);
        auto* GuideAnimal=Residents.FindRef(Parent);
        if ((Clan!=Id && !Head) || (Parent && !GuideAnimal))
        {
            UE_LOG(LogTemp,Warning,TEXT("Fauna: missing family for %s %d"),*Kind.ToString(),Id);
            return;
        }
        auto* Animal=World->SpawnActor<ABasinAnimal>();
        if (!Animal) return;
        Animal->ClanId=Clan;
        Animal->Leader=Head?Head:Animal;
        Animal->Guide=GuideAnimal;
        Animal->bYoung=Young;
        if (!Animal->Settle(Kind,Id,Route,Start,Scale))
        {
            UE_LOG(LogTemp,Warning,TEXT("Fauna: missing geometry or obstructed habitat for %s %d"),*Kind.ToString(),Id);
            Animal->Destroy();
            return;
        }
        if (Head) Animal->AddTickPrerequisiteActor(Head);
        if (GuideAnimal && GuideAnimal!=Head) Animal->AddTickPrerequisiteActor(GuideAnimal);
        Residents.Add(Id,Animal);
    };
    auto Offset=[](FRoute Trail,double X,double Y)
    {
        for (auto& P : Trail) P+=FVector(X,Y,0);
        return Trail;
    };
    // Separate ground lanes keep families together even when the adults turn around.
    const FRoute Slope={{-501,-3320,-6},{-502,-3030,0},{-505,-2770,0},{-501,-2480,0}};
    Spawn("Ram",1,1,0,false,Slope,.71f,1.f);
    Spawn("Ram",2,1,0,false,{{-739,-3410,-8},{-726,-3140,0},{-742,-2830,0},{-745,-2600,0}},.48f,.88f);
    Spawn("Ram",13,1,1,true,Offset(Slope,200,-30),.56f,.57f);
    Spawn("Ram",14,1,2,true,{{-630,-3370,-18},{-630,-3070,0},{-630,-2810,-1},{-630,-2600,-1}},.35f,.46f);

    const FRoute GullyA={{1070,362,0},{1215,290,-8},{1330,193,-20},{1500,45,-18}};
    const FRoute GullyB={{1080,142,0},{1210,87,-11},{1320,15,-20},{1405,-90,-20}};
    Spawn("Jerboa",3,3,0,false,GullyA,.76f,1.f);
    Spawn("Jerboa",4,3,0,false,GullyB,.16f,.88f);
    Spawn("Jerboa",15,3,3,true,Offset(GullyA,0,130),.66f,.64f);
    Spawn("Jerboa",16,3,3,true,Offset(GullyA,0,260),.54f,.54f);
    Spawn("Jerboa",17,3,4,true,Offset(GullyB,0,-135),.10f,.51f);

    const FRoute Den={{2220,-104,42},{1980,-104,25},{1740,-104,14},{1590,-28,-9}};
    Spawn("Fox",5,5,0,false,Den,0.f,1.f);
    Spawn("Fox",18,5,5,false,Offset(Den,0,-145),.21f,.85f);
    Spawn("Fox",19,5,18,true,Offset(Den,0,112),.17f,.51f);
    Spawn("Fox",20,5,18,true,Offset(Den,0,-265),.06f,.44f);

    const FRoute Salt={{-2200,-680,-79},{-2620,-536,-60},{-3100,-375,-111},{-3600,-200,-84},{-3790,-137,-60}};
    Spawn("Armadillo",6,6,0,false,Salt,.68f,1.f);
    Spawn("Armadillo",21,6,6,false,Offset(Salt,0,185),.62f,.88f);
    Spawn("Armadillo",22,6,6,true,Offset(Salt,0,360),.55f,.59f);
    Spawn("Armadillo",23,6,6,true,Offset(Salt,0,-132),.58f,.48f);

    // The flight routes are centre and radii in cm. Followers keep their
    // phase relative to the leader even as the flock changes speed.
    auto Crane=[&](int32 Id,bool Young,float Lag,float Span,float Z,float Size)
    {
        Spawn("Crane",Id,7,Id==7?0:7,Young,{{-1100,985,Z},{2350+Span,2050+Span,100}},.17f-Lag,Size);
    };
    Crane(7,false,0,0,1320,1.f);
    Crane(8,false,.024f,310,1385,.86f);
    Crane(24,false,.024f,-310,1350,.90f);
    Crane(25,true,.046f,556,1440,.60f);
    Crane(26,true,.046f,-556,1380,.58f);
    Crane(27,true,.051f,0,1330,.51f);

    const int32 Swarm[]={9,29,28,30,10,31,32};
    const float Sizes[]={1.f,.61f,.86f,.51f,.78f,.58f,.47f};
    for (int32 I=0;I<UE_ARRAY_COUNT(Swarm);++I)
    {
        const int32 Id=Swarm[I];
        Spawn("Moth",Id,9,I==0?0:9,Id>=29,{{-1440,-480,140.+(I%3)*31.},{155,120,23}},
            .11f+I/7.f,Sizes[I]);
    }

    // The nursery occupies three short shelves behind the southern patrol.
    // The two adults never compete for the same stretch of the road.
    Spawn("Maw",11,11,0,false,{{-7350,1890,9},{-7000,1680,-11},{-6650,1470,-3},{-6300,1260,19},
        {-5950,1050,71},{-5600,840,108},{-5250,630,127},{-4900,420,154}},.055f,1.f);
    Spawn("Maw",33,11,11,false,{{-8060,2180,-10},{-7990,2150,-10},{-7910,2200,-7}},.34f,.73f);
    Spawn("Maw",34,11,11,true,{{-7360,2490,-27},{-7280,2480,-34},{-7170,2450,-32}},.5f,.42f);
    Spawn("Maw",35,11,11,true,{{-6850,2460,-26},{-6780,2410,-29},{-6740,2340,-29}},.82f,.35f);

    Spawn("Veil",12,12,0,false,{{-3000,4900,4290},{4500,3350,190}},.61f,1.f);
    Spawn("Veil",36,12,12,false,{{-3000,4900,4900},{5300,4150,190}},.535f,.75f);
    Spawn("Veil",37,12,12,true,{{-3000,4900,5210},{3620,2470,190}},.538f,.43f);
    Spawn("Veil",38,12,12,true,{{-3000,4900,4590},{4500,3350,190}},.48f,.36f);

    for (const auto& Entry : Residents)
    {
        auto* Animal=Entry.Value;
        for (const auto& Pair : Residents)
        {
            auto* Other=Pair.Value;
            if (Animal->ClanId==Other->ClanId) Animal->Family.Add(Other);
            else if (Animal->IsLeader() && (Other->IsLeader() ||
                (Other->Life.Species=="Jerboa" && !Other->bYoung))) Animal->Neighbours.Add(Other);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Fauna: %d animals settled in Main"),Residents.Num());
}

int32 ABasinAnimal::GetFamilyCache() const
{
    int32 Count=0;
    for (auto Weak : Family) if (Weak.IsValid()) Count+=Weak->Life.Cached;
    return Count;
}

void ABasinAnimal::SenseClan(Basin::FSenses& Seen,const APawn* Visitor)
{
    if (Life.Species=="Jerboa") Seen.FamilyCache=GetFamilyCache();
    if (const auto* Head=Leader.Get(); Head && Head!=this)
    {
        Seen.bDisturbed=Head->bGroupThreat;
        Seen.bShadow=Head->bGroupShadow;
        return;
    }
    const auto NearFamily=[&](const AActor* Target,float Radius)
    {
        for (auto Member : Family)
            if (Member.IsValid() && FVector::DistSquared2D(Member->GetActorLocation(),Target->GetActorLocation())
                < Radius*Radius) return true;
        return false;
    };
    if (Visitor && !Life.Monster())
        Seen.bDisturbed=NearFamily(Visitor,Life.Species=="Ram"?540.f:Life.Species=="Fox"?400.f:265.f);
    for (auto Weak : Neighbours)
    {
        const auto* Other=Weak.Get();
        if (!Other) continue;
        if (Other->Life.Species=="Jerboa" && Other->Distance>85.f) Seen.bPreyOutside=true;
        if (Life.Species=="Jerboa" && Other->Life.Species=="Fox" && NearFamily(Other,320.f))
            Seen.bDisturbed=true;
        if (!Life.Monster() && Other->Life.Monster() &&
            (Other->Life.Flying()==Life.Flying() || Life.Species=="Armadillo"))
        {
            const float Reach=Other->Life.Flying()?2300.f:Other->Life.Action=="Bellow"?2600.f:1540.f;
            Seen.bShadow |= NearFamily(Other,Reach);
        }
    }
    bGroupThreat=Seen.bDisturbed;
    bGroupShadow=Seen.bShadow;
}

FString ABasinAnimal::ClanTitle() const
{
    int32 Adults=0,Young=0;
    for (auto Member : Family)
        if (Member.IsValid()) { if (Member->bYoung) ++Young; else ++Adults; }
    return FString::Printf(TEXT("%s群   ·   成体 %d  幼体 %d"),*SpeciesTitle(),Adults,Young);
}

FString ABasinAnimal::NamePlate() const
{
    const TCHAR* FamilyRole=bYoung ? TEXT("幼体") : IsLeader() ? TEXT("成体首领") :
        Guide.IsValid() ? TEXT("成体护卫") : TEXT("成体采集者");
    return FString::Printf(TEXT("%s  %02d   ·   %s"),*SpeciesTitle(),Number,FamilyRole);
}

void ABasinAnimal::SetClanView(bool bShow)
{
    if (bClanView==bShow) return;
    bClanView=bShow;
    ViewDistance=0.f;
    bOtherBank=false;
}

void ABasinAnimal::FrameClan(float Dt,FVector& Focus,FVector& Offset,float& Scale)
{
    const FName Kind=Life.Species;
    const bool Veil=Kind=="Veil", Maw=Kind=="Maw", Crane=Kind=="Crane", Moth=Kind=="Moth";
    // Constant extents avoid zooming in and out with the individual wing beats.
    const double HalfHeight=Veil?270.:Maw?198.:Crane?65.:Moth?24.:
        Kind=="Ram"?91.:Kind=="Fox"?49.:Kind=="Jerboa"?23.:29.;
    const double Radius=Veil?1080.:Maw?340.:Crane?181.:Moth?62.:
        Kind=="Ram"?130.:Kind=="Fox"?85.:Kind=="Jerboa"?46.:83.;
    const auto CentreOf=[&](const ABasinAnimal* A)
    {
        return A->GetActorLocation()+FVector(0,0,Life.Flying()?0.:HalfHeight*A->SizeFactor);
    };
    const double Azimuth=Life.Flying()?Facing+(Veil?62.:Crane?57.:39.):
        Maw?42.:Kind=="Ram"?122.:Kind=="Fox"?204.:Kind=="Armadillo"?145.:48.;
    const double Elevation=Veil?(bOtherBank?20.:-14.):Moth?55.:Crane?21.:Maw?23.:Kind=="Ram"?38.:32.;
    const FRotator View(-Elevation,Azimuth+(bOtherBank?0.:180.),0.);
    const FVector Axis=View.Vector(),Right=View.RotateVector(FVector::RightVector);
    const FVector Up=View.RotateVector(FVector::UpVector);
    const FVector Origin=GetActorLocation();
    FBox Extent(ForceInit);
    for (auto Weak : Family)
    {
        const auto* A=Weak.Get();
        if (!A) continue;
        const FVector P=CentreOf(A)-Origin;
        const FVector Projected(P.Dot(Axis),P.Dot(Right),P.Dot(Up));
        const FVector Padding=FVector(Radius*.6,Radius,HalfHeight+Radius*.42)*A->SizeFactor;
        Extent+=Projected-Padding;
        Extent+=Projected+Padding;
    }
    if (!Extent.IsValid) return;
    const FVector Mid=Extent.GetCenter(),Half=Extent.GetExtent();
    Focus=Origin+Mid.X*Axis+Mid.Y*Right+Mid.Z*Up;
    const float Fit=static_cast<float>(Half.X+FMath::Max(Half.Y/.50,Half.Z/.249));
    const float Needed=Fit*(Veil?.78f:Crane || Kind=="Fox"?.86f:Maw || Moth?.9f:1.f);
    // Pull back immediately for a straggler, ease in as the family reunites.
    ViewDistance=FMath::Max(Needed,FMath::FInterpTo(ViewDistance,Needed,Dt,2.6f));
    Offset=-Axis*ViewDistance;
    Scale=ViewDistance/455.f;
}
