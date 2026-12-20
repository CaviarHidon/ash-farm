#include "FarmStreetworks.h"

#include "FarmGlazing.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

namespace
{
// Binary layout shared with Tools/M04/Warehouse/city_kit.py. X and Z encode
// both orientation (including grade) and length. All pivots are in UE cm.
struct FStreetPlacement
{
    FVector3f Center, X, Z;
    float ScaleY;
};
static_assert(sizeof(FStreetPlacement)==40);

bool InstallStreets(AActor& Owner, int32& Count)
{
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("0_/Streetworks/Districts.bin")))
        || Data.Num()<16 || FMemory::Memcmp(Data.GetData(),"AFS2",4)!=0) return false;
    FMemoryReader Reader(Data);
    Reader.Seek(4);
    int32 Batches=0, Total=0, Panes=0;
    Reader << Batches << Total << Panes;
    if (Batches<=0 || Total<=0 || Total>Data.Num()/int32(sizeof(FStreetPlacement)) || Panes<0) return false;
    const bool bClassic=FParse::Param(FCommandLine::Get(),TEXT("ClassicFarm"));
    int32 ReadCount=0;
    TArray<FTransform> Transforms;
    for (int32 B=0; B<Batches; ++B)
    {
        uint16 Length=0, Reach=0;
        int32 Rows=0;
        Reader << Length << Reach << Rows;
        ANSICHAR Name[64]={};
        if (Reader.IsError() || !Length || Length>=sizeof(Name) || !Reach || Rows<=0 || Rows>Total-ReadCount
            || Reader.Tell()+Length+int64(Rows)*40>Reader.TotalSize()) return false;
        Reader.Serialize(Name,Length);
        ReadCount+=Rows;
        // Only the default farm has the expanded campus, silos and irrigation
        // runnels. The old terrain and gate are still playable in ClassicFarm.
        if (bClassic && FCStringAnsi::Strncmp(Name,"Reserve",7)==0)
        {
            Reader.Seek(Reader.Tell()+int64(Rows)*40);
            continue;
        }
        const FString Path=FString(TEXT("/Game/0_/Streetworks/SM_"))+ANSI_TO_TCHAR(Name);
        auto* Asset=LoadObject<UStaticMesh>(nullptr,*Path);
        if (!Asset) return false;
        Transforms.Reset(Rows);
        for (int32 I=0; I<Rows; ++I)
        {
            FStreetPlacement P;
            Reader.Serialize(&P,sizeof(P));
            const FVector Scale(P.X.Size(),P.ScaleY,P.Z.Size());
            if (Scale.ContainsNaN() || Scale.GetMin()<=0 || P.Center.ContainsNaN()) return false;
            const FQuat Rotation=FRotationMatrix::MakeFromXZ(FVector(P.X),FVector(P.Z)).ToQuat();
            Transforms.Emplace(Rotation,FVector(P.Center),Scale);
        }
        auto* Mesh=NewObject<UInstancedStaticMeshComponent>(&Owner,NAME_None,RF_Transient);
        Mesh->SetupAttachment(Owner.GetRootComponent());
        Mesh->SetMobility(EComponentMobility::Static);
        Mesh->SetStaticMesh(Asset);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        // The roof houses, awnings and larger steelwork should anchor to
        // their supports in direct light. Do not rasterise thousands of
        // gutter stones, treads or little joints into virtual shadow pages.
        const FVector Extent=Asset->GetBounds().BoxExtent;
        Mesh->SetCastShadow(Rows<1200 && Extent.Z>=28 && FMath::Max(Extent.X,Extent.Y)>=22);
        // Posts, fittings and paint are too thin to resolve in a distance
        // field. Leave the large structures in the indirect-lighting pass.
        Mesh->SetAffectDistanceFieldLighting(Extent.GetMin()>32 && Extent.Z>90 && Rows<400);
        Mesh->SetVisibleInRayTracing(false);
        Mesh->SetCullDistances(Reach*9/10,Reach);
        Mesh->AddInstances(Transforms,false,false,false);
        Mesh->RegisterComponent();
        Count+=Rows;
    }
    if (ReadCount!=Total || Reader.IsError() ||
        Reader.TotalSize()-Reader.Tell()!=int64(Panes)*36) return false;
    // No transparent material is baked into a shelter mesh. Register each
    // light with the same damage ledger as the farm and building windows.
    auto* Windows=Owner.GetWorld()->GetSubsystem<UFarmWindowSystem>();
    if (!Windows && Panes) return false;
    for (int32 I=0; I<Panes; ++I)
    {
        FVector3f Center, Across, Up;
        Reader << Center << Across << Up;
        if (Center.ContainsNaN() || Across.ContainsNaN() || Up.ContainsNaN()) return false;
        Windows->AddPane(&Owner,FVector(Center),FVector(Across),FVector(Up),true);
    }
    return !Reader.IsError() && Reader.AtEnd();
}
}

void UFarmStreetworks::OnWorldBeginPlay(UWorld& InWorld)
{
    Super::OnWorldBeginPlay(InWorld);
    if (InWorld.GetNetMode()==NM_DedicatedServer ||
        UGameplayStatics::GetCurrentLevelName(&InWorld,true)!=TEXT("Main")) return;
    FActorSpawnParameters Spawn;
    Spawn.ObjectFlags|=RF_Transient;
    AActor* Actor=InWorld.SpawnActor<AActor>(Spawn);
    if (!Actor) return;
    Owner=Actor;
    Actor->Tags.Add(TEXT("FarmStreetworks"));
    auto* Root=NewObject<USceneComponent>(Actor);
    Root->SetMobility(EComponentMobility::Static);
    Actor->SetRootComponent(Root);
    Root->RegisterComponent();
    const double Start=FPlatformTime::Seconds();
    if (!InstallStreets(*Actor,Count))
    {
        Actor->Destroy();
        Count=0;
        UE_LOG(LogTemp,Error,TEXT("Streetworks failed to load. Check Districts.bin and its mesh assets."));
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("Streetworks installed %d instances in %.1f ms"),Count,(FPlatformTime::Seconds()-Start)*1000.);
}

void UFarmStreetworks::SetDetailVisible(bool bVisible)
{
    if (Owner.IsValid()) Owner->SetActorHiddenInGame(!bVisible);
}
