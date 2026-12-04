#include "PlantBed.h"

#include "Components/BoxComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

int32 APlantBed::TotalCount = 0;

APlantBed::APlantBed()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.TickInterval = 0.25f;

    Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(Root);

    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
    Mesh->SetupAttachment(Root);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

    static ConstructorHelpers::FObjectFinder<UStaticMesh> BedMesh(
        TEXT("/Game/PolygonFarm/Meshes/Props/SM_Prop_PlantBox_Large_01.SM_Prop_PlantBox_Large_01"));
    if (BedMesh.Succeeded())
    {
        Mesh->SetStaticMesh(BedMesh.Object);
    }

    CollisionBox = CreateDefaultSubobject<UBoxComponent>(TEXT("CollisionBox"));
    CollisionBox->SetupAttachment(Root);
    CollisionBox->SetCollisionProfileName(TEXT("OverlapAllDynamic"));

    PlantingPoint = CreateDefaultSubobject<USceneComponent>(TEXT("PlantingPoint"));
    PlantingPoint->SetupAttachment(Root);

    if (BedMesh.Succeeded())
    {
        const FBoxSphereBounds Bounds = BedMesh.Object->GetBounds();
        CollisionBox->SetBoxExtent(Bounds.BoxExtent + FVector(10.0f));
        CollisionBox->SetRelativeLocation(Bounds.Origin);
        PlantingPoint->SetRelativeLocation(Bounds.Origin + FVector(0.0f, 0.0f, Bounds.BoxExtent.Z + 20.0f));
    }
    else
    {
        CollisionBox->SetBoxExtent(FVector(100.0f, 150.0f, 40.0f));
        PlantingPoint->SetRelativeLocation(FVector(0.0f, 0.0f, 40.0f));
    }
}

APlantBed::~APlantBed() = default;

void APlantBed::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);

    // Blueprint subclasses may already supply their own PolygonFarm display mesh.
    TArray<UStaticMeshComponent*> MeshComponents;
    GetComponents<UStaticMeshComponent>(MeshComponents);
    bool bHasBlueprintDisplayMesh = false;
    for (UStaticMeshComponent* Component : MeshComponents)
    {
        if (Component != Mesh && Component && Component->GetStaticMesh())
        {
            bHasBlueprintDisplayMesh = true;
            break;
        }
    }
    Mesh->SetVisibility(!bHasBlueprintDisplayMesh);
    RefreshSoilState();
}

void APlantBed::BeginPlay()
{
    Super::BeginPlay();
    RefreshSoilState();
    ++TotalCount;
    bCountedInPlay = true;
    UE_LOG(LogTemp, Log, TEXT("PlantBed %d ready: fertility %.1f, moisture %.1f, radiation %.1f"),
        BedID, SoilFertility, Moisture, RadiationLevel);
}

void APlantBed::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);

    if (FertilityLossPerSecond > 0.0f && SoilFertility > 0.0f)
    {
        SetSoilFertility(SoilFertility - FertilityLossPerSecond * DeltaTime);
    }

    // This is a bed-level demonstration; the real crop lifecycle belongs to M03.
    if (bSimulateGrowth && Moisture > KINDA_SMALL_NUMBER && GrowthProgress < 100.0f)
    {
        GrowthProgress = FMath::Clamp(
            GrowthProgress + BaseGrowthPerSecond * GetGrowthSpeedMultiplier() * DeltaTime,
            0.0f, 100.0f);
        if (GrowthProgress >= 100.0f)
        {
            UE_LOG(LogTemp, Log, TEXT("PlantBed %d growth demonstration reached 100%%"), BedID);
        }
    }
}

void APlantBed::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (bCountedInPlay)
    {
        --TotalCount;
        bCountedInPlay = false;
    }
    Super::EndPlay(EndPlayReason);
}

float APlantBed::GetSoilFertility() const
{
    return SoilFertility;
}

void APlantBed::SetSoilFertility(float Fertility)
{
    SoilFertility = FMath::Clamp(Fertility, 0.0f, FMath::Max(1.0f, MaxFertility));
    RefreshSoilState();
}

float APlantBed::GetMoisture() const
{
    return Moisture;
}

float APlantBed::GetRemainingMoistureCapacity() const
{
    if (!FMath::IsFinite(Moisture) || !FMath::IsFinite(MaxMoisture)
        || Moisture < 0.0f || MaxMoisture < 1.0f)
    {
        return 0.0f;
    }

    return FMath::Max(0.0f, MaxMoisture - Moisture);
}

float APlantBed::ApplyWater(float Amount)
{
    if (!FMath::IsFinite(Amount) || Amount <= 0.0f)
    {
        return 0.0f;
    }

    const float AddedMoisture = FMath::Min(Amount, GetRemainingMoistureCapacity());
    if (AddedMoisture <= 0.0f)
    {
        return 0.0f;
    }

    const float PreviousMoisture = Moisture;
    Moisture = FMath::Clamp(PreviousMoisture + AddedMoisture, 0.0f, MaxMoisture);
    return Moisture - PreviousMoisture;
}

float APlantBed::GetGrowthSpeedMultiplier() const
{
    switch (SoilQuality)
    {
    case ESoilQuality::Poor:
        return 0.5f;
    case ESoilQuality::Normal:
        return 1.0f;
    case ESoilQuality::Fertile:
        return 1.5f;
    default:
        return 1.0f;
    }
}

FText APlantBed::GetSoilQualityText() const
{
    switch (SoilQuality)
    {
    case ESoilQuality::Poor:
        return NSLOCTEXT("AshFarmSoil", "Poor", "贫瘠");
    case ESoilQuality::Normal:
        return NSLOCTEXT("AshFarmSoil", "Normal", "普通");
    case ESoilQuality::Fertile:
        return NSLOCTEXT("AshFarmSoil", "Fertile", "肥沃");
    default:
        return NSLOCTEXT("AshFarmSoil", "Unknown", "未知");
    }
}

void APlantBed::RefreshSoilState()
{
    MaxFertility = FMath::Max(1.0f, MaxFertility);
    MaxMoisture = FMath::Max(1.0f, MaxMoisture);
    SoilFertility = FMath::Clamp(SoilFertility, 0.0f, MaxFertility);
    Moisture = FMath::Clamp(Moisture, 0.0f, MaxMoisture);
    RadiationLevel = FMath::Max(0.0f, RadiationLevel);
    Toxicity = FMath::Max(0.0f, Toxicity);

    const ESoilQuality PreviousQuality = SoilQuality;
    if (SoilFertility < 30.0f)
    {
        SoilQuality = ESoilQuality::Poor;
    }
    else if (SoilFertility >= 70.0f)
    {
        SoilQuality = ESoilQuality::Fertile;
    }
    else
    {
        SoilQuality = ESoilQuality::Normal;
    }

    if (PreviousQuality != SoilQuality && GetWorld() && GetWorld()->IsGameWorld())
    {
        UE_LOG(LogTemp, Log, TEXT("PlantBed %d soil changed to %s (fertility %.1f)"),
            BedID, *GetSoilQualityText().ToString(), SoilFertility);
    }
}

int32 APlantBed::GetTotalCount()
{
    return TotalCount;
}
