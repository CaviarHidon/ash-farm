#include "EclipseFlock.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

namespace TideFlight
{
    // Metres from the basin datum. X north, Y east. Leave the eastern brood
    // chamber above its petals, arc around the north face of the hall, then
    // follow the road grade about 30 m above the 04 deck.
    struct FStation
    {
        double Distance;
        FVector Position;
    };
    const FStation Corridor[] = {
        {0, {80,75,8}},         {13.49, {78,72,21}},     {32.36, {66,58,25}},
        {57.76, {56,35,21}},    {72., {53,22,16}},       {102.29, {57,-8,15}},
        {142.12, {64,-45,28}},  {168.12, {64,-69,38}},   {191.14, {64,-92,39}},
        {219.45, {63,-120,35}}, {248.87, {78,-145,31}},  {280.5, {104,-163,31}},
        {315.51, {139,-162,31}},{355.77, {178,-162,41}}, {395.33, {215,-162,55}},
        {470.01, {285,-162,81}},{556.43, {366,-159,111}},{624.85, {430,-162,135}},
        {689.85, {495,-162,135}},{732.28, {537,-162,141}}
    };
    constexpr int32 Last = UE_ARRAY_COUNT(Corridor)-1;

    FVector Sample(double Distance)
    {
        if (Distance<=0.) return Corridor[0].Position;
        for (int32 i=1; i<=Last; ++i)
        {
            const auto& From = Corridor[i-1];
            const auto& To = Corridor[i];
            if (Distance<=To.Distance)
            {
                return FMath::Lerp(From.Position,To.Position,(Distance-From.Distance)/(To.Distance-From.Distance));
            }
        }
        return Corridor[Last].Position;
    }
}

AEclipseFlock::AEclipseFlock()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = .5f;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Basin")));
    SetActorEnableCollision(false);
    for (const TCHAR* PartName : {TEXT("Mantle"),TEXT("Tail"),TEXT("FinL"),TEXT("FinR")})
    {
        auto* Batch = CreateDefaultSubobject<UInstancedStaticMeshComponent>(PartName);
        Batch->SetupAttachment(RootComponent);
        Batch->SetMobility(EComponentMobility::Movable);
        Batch->SetCollisionProfileName(TEXT("NoCollision"));
        Batch->SetGenerateOverlapEvents(false);
        Batch->SetCanEverAffectNavigation(false);
        Batch->SetCastShadow(false);
        Parts.Add(Batch);
    }
    Progress[0] = 91.;
    Progress[1] = 262.;
    Progress[2] = 515.;
}

void AEclipseFlock::LoadParts()
{
    for (auto& Batch : Parts)
    {
        const FString Name = TEXT("SM_Drifter_") + Batch->GetName();
        const FString Path = TEXT("/Game/0_/Warehouse/Greyline/Caldera/") + Name + TEXT(".") + Name;
        Batch->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*Path));
    }
    bLoaded = true;
}

void AEclipseFlock::SetPollution(int32 Percent)
{
    Pollution = FMath::Clamp(Percent,0,100);
    if (Pollution > 0 && !IsActorTickEnabled())
    {
        Progress[0] = 0.;
        Progress[1] = -200.;
        Progress[2] = -420.;
        SetActorTickEnabled(true);
    }
}

void AEclipseFlock::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    using namespace TideFlight;
    const auto* PC = GetWorld()->GetFirstPlayerController();
    if (!PC) return;
    FVector Eye;
    FRotator View;
    PC->GetPlayerViewPoint(Eye,View);
    const FVector Observer = GetActorTransform().InverseTransformPosition(Eye)*.01;

    // The three families share four draw batches. Outside the flight corridor
    // only their route distances advance, and no actors enter the fauna census.
    const bool Returning = Pollution==0;
    Turn = FMath::FInterpConstantTo(Turn,Returning?1.f:0.f,DeltaSeconds,.74f);
    const double Speed = Returning ? -13.*Turn : (4.6+.04*Pollution)*(1.-Turn);
    Beat += DeltaSeconds*3.2f;
    FTransform Poses[4][8];
    int32 Count = 0;
    bool AllHome = Returning;
    const double Length = Corridor[Last].Distance;
    for (int32 Family=0; Family<3; ++Family)
    {
        double& D = Progress[Family];
        D += DeltaSeconds*Speed;
        if (Returning && D<=0.) continue;
        AllHome = false;
        if (D>=Length) D = FMath::Fmod(D,Length);
        if (D<=0.) continue;

        const FVector At = Sample(D);
        const double Range = FVector::Dist(At,Observer);
        if (Range>=155.) continue;
        const double Spread = FMath::SmoothStep(0.,19.,FMath::Min(D,Length-D));
        const double Fade = Spread * FMath::SmoothStep(0.,35.,155.-Range);
        if (Fade<.01) continue;
        const FVector Tangent = (Sample(D+6.)-Sample(D-6.)).GetSafeNormal();
        const FRotator Course = Tangent.Rotation();
        // The youngest stays close to the guiding adult; the second adult
        // shelters its flank. Reverse facing in place before the return flight.
        const int32 Size = Family==2 ? 2 : 3;
        for (int32 i=0; i<Size; ++i)
        {
            const bool Young = i==1;
            const double T = Beat + Family*1.87 + i*2.34;
            const double Stroke = FMath::Sin(Young ? 1.39*T : T);
            const double Bank = 9.*FMath::Sin(.41*T) + 18.*FMath::Sin(Turn*UE_PI);
            const FRotator Facing(Course.Pitch*(1.-2.*Turn) + 3.*Stroke,
                Course.Yaw+180.*Turn+3.*FMath::Cos(.56*T),Bank);
            const double Lane = i==0 ? 0. : Young ? -3.1 : 3.9;
            const double Trail = i==0 ? 0. : Young ? -3.7 : -6.4;
            const FVector Slot = FRotator(0.,Course.Yaw+180.*Turn,0.).RotateVector(
                FVector(Trail,Lane+.68*FMath::Sin(.61*T),.45*FMath::Cos(T)+(Young?-.52:.21)));
            const double Scale = Fade*(i==0 ? 1. : Young ? .53 : .88);
            const FTransform Pose(Facing,(At+Spread*Slot)*100.,FVector(Scale));
            Poses[0][Count] = Pose;
            Poses[1][Count] = FTransform(FRotator(7.*Stroke,16.*FMath::Cos(T),0.),FVector(-77.,0.,-6.))*Pose;
            for (int32 Side : {-1,1})
            {
                const double Flex = 4.+19.*Stroke + Side*Bank*.25;
                Poses[Side<0 ? 2 : 3][Count] =
                    FTransform(FRotator(0.,0.,-Side*Flex),FVector(10.,Side*36.,0.))*Pose;
            }
            ++Count;
        }
    }

    if (Count && !bLoaded) LoadParts();
    if (bLoaded)
    {
        for (int32 i=0; i<Parts.Num(); ++i)
        {
            auto& Batch = Parts[i];
            while (Batch->GetInstanceCount()>Count) Batch->RemoveInstance(Batch->GetInstanceCount()-1);
            for (int32 j=0; j<Count; ++j)
            {
                if (j>=Batch->GetInstanceCount()) Batch->AddInstance(Poses[i][j]);
                else Batch->UpdateInstanceTransform(j,Poses[i][j],false,j==Count-1,true);
            }
        }
    }
    SetActorTickInterval(Count ? .033f : .5f);
    if (AllHome) SetActorTickEnabled(false);
}
