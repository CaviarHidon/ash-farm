#include "Farmstead.h"
#include "FarmGlazing.h"
#include "AshFarm.h"
#include "PlantBed.h"
#include "PlantBase.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "NavigationSystem.h"
#include "TimerManager.h"

namespace Farmstead
{
// Architectural coordinates in cm: east, north, elevation. The level uses +X north.
static FVector P(double E,double N,double H) { return FVector(N,E,H); }

static UMaterialInterface* Finish(const FString& Name)
{
    return LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/0_/Farmstead/M_%s.M_%s"),*Name,*Name));
}

static AActor* Assembly(UWorld* W,FVector At=FVector::ZeroVector)
{
    auto* Owner=W->SpawnActor<AActor>();
    auto* Root=NewObject<USceneComponent>(Owner);
    Owner->SetRootComponent(Root);
    Root->RegisterComponent();
    Owner->SetActorLocation(At);
    Owner->Tags.Add("GreylineEstate");
    return Owner;
}

static void PlantMaterials(UInstancedStaticMeshComponent* Rows)
{
    UStaticMesh* Mesh=Rows->GetStaticMesh();
    for (int I=0;I<Mesh->GetStaticMaterials().Num();++I)
    {
        auto* Source=Mesh->GetMaterial(I);
        const bool Leaves=Source && Source->GetName().Contains(TEXT("Leaves"));
        Rows->SetMaterial(I,Finish(Leaves?TEXT("leaves"):TEXT("crops")));
    }
}

struct FKit
{
    AActor* Owner;
    TMap<FString,UInstancedStaticMeshComponent*> Groups;
    bool bStructural;
    explicit FKit(AActor* In,bool bCastStructuralShadows=false):Owner(In),bStructural(bCastStructuralShadows) {}
    FKit(const FKit&)=delete;
    FKit& operator=(const FKit&)=delete;

    ~FKit()
    {
        // All transforms are local. Register the completed batches once, so the
        // renderer, physics and navigation never see a partially built facade.
        for (const auto& Pair:Groups)
            Pair.Value->RegisterComponent();
    }

    UInstancedStaticMeshComponent* Batch(const FString& Mat,bool Round=false,bool Solid=false,UStaticMesh* Crop=nullptr)
    {
        const FString Key=Mat+(Round?TEXT("C"):TEXT("B"))+(Solid?TEXT("+"):TEXT("-"));
        auto*& Part=Groups.FindOrAdd(Key);
        if (!Part)
        {
            Part=NewObject<UInstancedStaticMeshComponent>(Owner);
            Part->SetupAttachment(Owner->GetRootComponent());
            Part->SetStaticMesh(Crop?Crop:LoadObject<UStaticMesh>(nullptr,Round?
                TEXT("/Engine/BasicShapes/Cylinder.Cylinder"):TEXT("/Engine/BasicShapes/Cube.Cube")));
            if (Crop) PlantMaterials(Part);
            else Part->SetMaterial(0,Finish(Mat));
            Part->SetCollisionProfileName(Solid?TEXT("BlockAll"):TEXT("NoCollision"));
            Part->SetCanEverAffectNavigation(Solid);
            Part->SetGenerateOverlapEvents(false);
            if (!Solid) Part->SetVisibleInRayTracing(false);
            Part->SetCastShadow((Solid || bStructural) && Mat!=TEXT("glass"));
        }
        return Part;
    }
    void B(const char* M,double E,double N,double Z,double W,double L,double H,bool Solid=false,FRotator R=FRotator::ZeroRotator)
    {
        Batch(M,false,Solid)->AddInstance(FTransform(R,P(E,N,Z),P(W,L,H)/100.));
    }
    void C(const char* M,double E,double N,double Z,double Radius,double H,bool Solid=false)
    {
        Batch(M,true,Solid)->AddInstance(FTransform(FQuat::Identity,P(E,N,Z),FVector(Radius*2,Radius*2,H)/100.));
    }
    // Vertical face of a gauge or fan on a north/south wall. As with Beam,
    // decorative metalwork always goes into the non-colliding instance batch.
    void Disc(const char* M,double E,double N,double Z,double Radius,double Depth)
    {
        Batch(M,true,false)->AddInstance(FTransform(FRotator(90,0,0),P(E,N,Z),
            FVector(Radius*2,Radius*2,Depth)/100.));
    }
    void Louvres(int E,int N,int Z,int W,int Rows)
    {
        B("dark",E,N,Z,W,10,Rows*14+10);
        for(int I=0;I<Rows;++I)
            B("zinc",E,N-9,Z+14*I-7*(Rows-1),W-12,20,5,false,FRotator(27,0,0));
    }
    void Beam(const char* M,FVector A,FVector End,double W,double D=0)
    {
        const FVector Axis=End-A;
        Batch(M)->AddInstance(FTransform(FRotationMatrix::MakeFromX(Axis).ToQuat(),(A+End)/2,
            FVector(Axis.Size(),W,D>0?D:W)/100.));
    }
    void Light(double E,double N,double Z,float Power,float Reach)
    {
        auto* Lamp=NewObject<UPointLightComponent>(Owner);
        Lamp->SetupAttachment(Owner->GetRootComponent());
        Lamp->SetRelativeLocation(P(E,N,Z));
        Lamp->SetLightColor(FLinearColor(1,.56f,.22f));
        Lamp->SetIntensity(Power);
        Lamp->SetAttenuationRadius(Reach);
        Lamp->SetCastShadows(false);
        Lamp->RegisterComponent();
    }
    void Rail(int E,int N,int Z,int Length)
    {
        for (int H:{42,96}) B("steel",E,N,Z+H,Length,6,5);
        for (int I=0;I<=Length;I+=100) B("steel",E-Length/2+I,N,Z+50,6,6,100);
    }
    void Crate(int E,int N,int Z)
    {
        B("wood",E,N,Z+43,100,85,86,true);
        for (int H:{8,77}) B("rust",E,N,Z+H,104,90,8);
        for (int D:{-42,42}) B("dark",E+D,N,Z+43,6,92,88);
        B("paper",E,N-44,Z+49,28,3,13);
    }
    // The dimensions run between the centres of the outer stops. Keep the
    // glazing and the two-sided rebate on the same axes, including roof lights.
    void Sash(FVector Centre,FVector Across,FVector Up,int Cols,int Rows,bool Solid,
              const char* FinishMat="face_zinc",double Bar=5.,double Depth=14.)
    {
        const FVector U=Across/Cols,V=Up/Rows;
        const double W=U.Size(),H=V.Size();
        const FQuat Rotation=FRotationMatrix::MakeFromXY(U,V).ToQuat();
        auto Stop=[&](const FVector& At,double Width,double Height)
        {
            const double Projection=Depth+(Width>Height?1.:0.);
            Batch("dark")->AddInstance(FTransform(Rotation,At,FVector(Width,Height,Projection)/100.));
            Batch(FinishMat)->AddInstance(FTransform(Rotation,At,FVector(Width-2,Height-2,Projection+3)/100.));
        };
        for(int I=0;I<=Cols;++I)
            Stop(Centre+U*(I-.5*Cols),Bar,H*Rows+Bar);
        for(int J=0;J<=Rows;++J)
            Stop(Centre+V*(J-.5*Rows),W*Cols+Bar,Bar);

        const FTransform& World=Owner->GetActorTransform();
        const FVector Span=World.TransformVector(U*((W-Bar+1)/W));
        const FVector Rise=World.TransformVector(V*((H-Bar+1)/H));
        for(int I=0;I<Cols;++I) for(int J=0;J<Rows;++J)
        {
            const FVector At=Centre+U*(I+.5-.5*Cols)+V*(J+.5-.5*Rows);
            FarmGlazing::Add(Owner,World.TransformPosition(At),Span,Rise,Solid);
        }
    }
    void Window(int E,int N,double Z,double W,double H,int Cols,int Rows)
    {
        Sash(P(E,N,Z),P(W,0,0),P(0,0,H),Cols,Rows,true,"face_steel",6,23);
        B("slate",E,N-8,Z-H/2-6,W+20,41,9);
        B("face_zinc",E,N-22,Z+H/2+8,W+18,55,7);
        for(int D:{-1,1})
        {
            B("dark",E+D*(W/2+6),N-9,Z,8,20,H+9);
            for(int J:{-1,1}) B("brass",E+D*(W/2+6),N-20,Z+J*(H/2-8),4,4,4);
        }
    }
    void Door(int E,int N,int Z)
    {
        B("dark",E,N,Z+129,196,21,258);
        B("wood",E,N-12,Z+125,170,8,244);
        for (int D:{-75,0,75}) B("steel",E+D,N-21,Z+124,6,6,243);
        B("brass",E+16,N-26,Z+115,6,7,26);
        B("dark",E,N-30,Z+273,90,39,11);
        B("warm",E,N-32,Z+265,74,27,7);
    }
    void Solar(int E,int N,int Z,int W,int L,double Angle)
    {
        FRotator R(0,0,Angle);
        const FVector Origin=P(E,N,Z);
        B("zinc",E,N,Z,W,L,12,false,R);
        for (int I=0;I<4;++I) for (int J=0;J<6;++J)
        {
            FVector Q=Origin+R.RotateVector(P((I-1.5)*W/4.,(J-2.5)*L/6.,9));
            B("cell",Q.Y,Q.X,Q.Z,W/4.-4,L/6.-4,7,false,R);
        }
    }
};

void LabWindows(AActor* Owner)
{
    FKit K(Owner);
    // Each rafter runs down the 15 degree slope toward the east wall.
    // In the laboratory's coordinate system north is local X and east is Y.
    const double Pitch=FMath::Tan(FMath::DegreesToRadians(15.));
    K.Sash(P(435,0,291),P(0,780,0),P(-334,0,334*Pitch),6,3,true,"face_zinc",6,10);
    K.Sash(P(595,0,151),P(0,780,0),P(0,0,196),6,2,true,"face_steel",7,13);
    K.B("face_zinc",603,0,50,24,807,7);
    for(int D:{-1,1})
    {
        const int N=395*D;
        K.Sash(P(430,N,129.5),P(330,0,0),P(0,0,153),6,1,true);
        for(int I=0;I<6;++I)
        {
            const double E=265+(I+.5)*55;
            const double Roof=291+(435-E)*Pitch;
            const double Head=Roof-13;
            K.Sash(P(E,N,(206+Head)/2),P(55,0,0),P(0,0,Head-206),1,1,true);
            K.B("face_steel",E,N,Roof-6,55,15,16);
        }
        K.B("face_zinc",430,N+D*7,51,332,22,8);
        // Folded corner seams, cover strips and fasteners on the insulated
        // panels. The entire Y=-200..0 route remains open at both ends.
        for(int E:{-584,-491,-390,-293,-211,11,211,258})
        {
            K.B("face_steel",E,N+D*9,166,7,7,321);
            for(int H:{26,119,287}) K.B("brass",E,N+D*13,H,4,3,5);
        }
        K.B("face_zinc",-400,N+D*9,110,392,8,7);
        K.B("face_zinc",135,N+D*9,110,252,8,7);
        K.B("face_zinc",-166,N+D*10,324,868,14,15);
    }
    for(int I=-3;I<=3;++I)
    {
        K.B("face_steel",-604,I*124,165,7,11,326);
        for(int J:{24,119,296}) K.B("face_zinc",-610,I*124,J,7,7,6);
    }
}

void Refresh(APlantBed* Bed,UStaticMesh* Mesh)
{
    if (!Bed->ActorHasTag("ProductionField")) return;
    auto* Rows=Bed->FindComponentByClass<UInstancedStaticMeshComponent>();
    if (!Rows) return;
    Rows->ClearInstances();
    Rows->SetStaticMesh(Mesh);
    if (!Mesh || !IsValid(Bed->CurrentPlant)) return;
    PlantMaterials(Rows);
    const auto& Config=Bed->CurrentPlant->GetConfig();
    const FName Seed=Config.SeedItemId;
    const int Stage=Bed->CurrentPlant->GetVisualStage();
    const bool Tall=Seed=="Seed_Corn";
    const double Span=Tall?102:Seed=="Seed_Potato"?92:78;
    const double Factor=Stage==0?.39:Stage==1?.72:1.;
    const auto Bounds=Mesh->GetBoundingBox();
    const double Scale=Span*Factor/FMath::Max(1.,Bounds.GetSize().X);
    FRandomStream Random(91+Bed->BedID);
    TArray<FTransform> Instances;
    for (int I=-7;I<=7;++I) for (int J=0;J<(Tall?17:20);++J)
    {
        const double Size=Scale*Random.FRandRange(.91f,1.05f);
        FVector Q=P(I*85+Random.FRandRange(-5,5),-760+J*(Tall?95:80)+Random.FRandRange(-6,6),
                    19-Bounds.Min.Z*Size);
        Instances.Emplace(FRotator(0,Random.FRandRange(0,360),0),Q,FVector(Size));
    }
    Rows->AddInstances(Instances,false,false,false);
}

static void Fields(UWorld* World)
{
    for (TActorIterator<APlantBed> It(World);It;++It)
    {
        APlantBed* Bed=*It;
        const int ID=Bed->BedID;
        if (ID<0 || ID>=6) continue;
        const int Sign=(ID%2)?1:-1;
        const int E=Sign*1210,N=-1150-(ID/2)*2200;
        Bed->SetActorLocationAndRotation(P(E,N,0),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
        Bed->Tags.Add("ProductionField");
        auto* Box=Bed->FindComponentByClass<UBoxComponent>();
        Box->SetBoxExtent(FVector(HalfLength,HalfWidth,42));
        Box->SetRelativeLocation(FVector(0,0,38));
        UStaticMesh* Crop=nullptr;
        TArray<UStaticMeshComponent*> Parts;
        Bed->GetComponents(Parts);
        for (auto* Part:Parts)
        {
            if (Part->GetFName()=="CropMesh") Crop=Part->GetStaticMesh();
            Part->SetVisibility(false);
        }
        auto* Rows=NewObject<UInstancedStaticMeshComponent>(Bed,TEXT("FieldRows"));
        Rows->SetupAttachment(Bed->GetRootComponent());
        Rows->SetVisibleInRayTracing(false);
        Rows->SetCastShadow(false);
        Rows->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Rows->SetCanEverAffectNavigation(false);
        Rows->RegisterComponent();
        Refresh(Bed,Crop);
        FKit K(Assembly(World,P(E,N,0)));
        K.B("tilled",0,0,6,1330,1690,14);
        auto* Soil=K.Batch("tilled");
        for (int I=-7;I<=7;++I)
        {
            K.B("tilled",I*85,0,16,73,1660,13);
            K.B("rubber",I*85+33,0,24,3,1650,3);
        }
        FTimerHandle SoilTimer;
        World->GetTimerManager().SetTimer(SoilTimer,FTimerDelegate::CreateWeakLambda(Bed,
            [Bed,Surface=TWeakObjectPtr<UInstancedStaticMeshComponent>(Soil),Last=-1]() mutable
            {
                const int Wet=Bed->GetMoisture()>30?1:0;
                if (Surface.IsValid() && Wet!=Last)
                {
                    Surface->SetMaterial(0,Finish(Wet?TEXT("moist"):TEXT("tilled")));
                    Last=Wet;
                }
            }),.5f,true,0.f);

        for (int S:{-1,1})
        {
            K.B("concrete",0,845*S,14,1350,16,32);
            K.B("concrete",S*667,0,14,16,1688,32);
            for (int J=-4;J<=4;++J)
                K.B("rust",S*666,J*200,38,9,10,76);
            K.B("wood",S*666,0,65,8,1650,9);
            K.B("brass",S*666,0,39,6,1650,5);
        }
        // Walkable channels and three narrow bridges per plot.
        const int U=-Sign*739;
        K.B("channel",U,0,5,105,1680,7);
        K.B("glass",U,0,11,104,1680,3);
        for (int Side:{-1,1}) K.B("concrete",U+Side*58,0,11,12,1700,22);
        for (int V:{-760,0,760})
        {
            K.B("tread",U,V,24,153,123,7);
            K.C("brass",U+Sign*49,V,47,6,50);
            K.C("oxblood",U+Sign*49,V,72,19,5);
            K.B("dark",U-Sign*54,V,59,14,14,79);
            K.B("warm",U-Sign*54,V,101,26,26,10);
            K.B("steel",U-Sign*54,V,111,37,37,8);
            if (V) K.Light(U-Sign*80,V,145,4550,532);
        }
    }
}

// All dimensions in cm. Local origins at room centres; +N is inward from front door.
struct FRoom : FKit
{
    FRoom(UWorld* W,int E,int N,int Z=0):FKit(Assembly(W,P(E,N,Z))) {}
    void Portal(int E,int N,int Half,int H,const char* Mat,int Gap=105,
                FIntRect Opening=FIntRect(0,0,0,0))
    {
        for(int D:{-1,1})
        {
            auto Wall=[&](int Left,int Right,int Base,int Top)
            {
                B(Mat,E+D*(Left+Right)*.5,N,(Base+Top)*.5,Right-Left,22,Top-Base,true);
            };
            if(Opening.Width()>0)
            {
                Wall(Gap,Opening.Min.X,0,H);
                Wall(Opening.Max.X,Half,0,H);
                Wall(Opening.Min.X,Opening.Max.X,0,Opening.Min.Y);
                Wall(Opening.Min.X,Opening.Max.X,Opening.Max.Y,H);
            }
            else Wall(Gap,Half,0,H);
            B("steel",E+D*Gap,N,130,12,32,260,true);
            B("brass",E+D*Gap,N-17,123,11,3,47);
        }
        B(Mat,E,N,(H+260)*.5,2*Gap,22,H-260,true);
        B("steel",E,N,261,2*Gap+16,31,10);
        B("warm",E,N-23,277,75,11,7);
        B("tread",E,N,4,2*Gap,52,6);
    }
    void Lamp(int E,int N,int Z,int Power=14000)
    {
        B("dark",E,N,Z,125,26,9);
        B("warm",E,N,Z-6,113,21,5);
        Light(E,N,Z-30,Power,650);
    }
    void Desk(int E,int N,int W)
    {
        B("wood",E,N,88,W,82,10,true);
        for(int S:{-1,1})
        {
            B("steel",E+S*(W/2-23),N,44,41,74,84,true);
            for(int I=0;I<4;++I)
            {
                B("slate",E+S*(W/2-23),N-38,14+19*I,38,4,17);
                B("brass",E+S*(W/2-23),N-41,18+19*I,14,4,3);
            }
        }
        B("paper",E,N-11,94,42,32,1,false,FRotator(0,12,0));
        C("dark",E-57,N,96,12,5);
        Beam("steel",P(E-57,N,98),P(E-72,N,148),4);
        Beam("steel",P(E-72,N,148),P(E-43,N-10,156),4);
        C("rust",E-43,N-10,153,14,11);
        C("warm",E-43,N-10,146,12,4);
        Light(E-43,N-12,136,1850,176);
    }
    void Rack(int E,int N,int W,int Levels,bool Clinic=false)
    {
        for(int S:{-1,1}) for(int T:{-1,1}) B("steel",E+S*W/2,N+T*29,Levels*28,6,7,Levels*56,true);
        for(int I=0;I<Levels;++I)
        {
            int H=10+I*56;
            B("wood",E,N,H,W,63,6,true);
            B("rust",E,N-32,H,W,4,8);
            for(int J=0;J<W/54;++J)
            {
                int X=E-W/2+29+54*J;
                if(Clinic || (J+I)%3==0)
                {
                    for(int D:{-1,1})
                    {
                        C(Clinic?"bone":"olive",X+D*11,N-6,H+18,10,30);
                        C("rust",X+D*11,N-6,H+34,10,4);
                        B("paper",X+D*11,N-16,H+19,13,2,11);
                    }
                }
                else
                {
                    B((J+I)%2?"painted":"canvas",X,N,H+20,48,49,34);
                    B("dark",X,N,H+34,49,51,5);
                    B("paper",X,N-25,H+20,23,2,10);
                }
            }
        }
    }
    void Bed(int E,int N,int Z,bool Medical)
    {
        B("steel",E,N,Z+34,114,214,12,true);
        B("bone",E,N,Z+51,111,209,22,true);
        B(Medical?"cell":"olive",E,N-29,Z+63,112,153,7);
        B("paper",E,N+72,Z+67,77,41,14);
        for(int D:{-1,1}) for(int T:{-1,1}) B("dark",E+D*54,N+T*102,Z+43,6,6,85,true);
        for(int D:{-1,1}) B("brass",E,N+D*102,Z+78,108,5,5);
    }
    void Board(int E,int N,int Z)
    {
        B("rust",E,N,Z,181,9,108);
        B("canvas",E,N-6,Z,169,4,99);
        for(int I=0;I<5;++I)
        {
            int X=E-62+I*31,H=Z+(I%2?17:-16);
            B("paper",X,N-10,H,26,2,38,false,FRotator(0,0,I*5-11));
            B("oxblood",X,N-12,H+13,4,3,4);
        }
    }
};

static void Porch(FKit& A,int Type)
{
    // Windward gable, standing seams on the uncovered roof, and a return
    // from each eaves trough to the wall. Keep the west solar bank clear.
    A.B("dark",0,0,529,36,1042,15);
    for(int Y=-440;Y<=440;Y+=176)
        A.Beam("steel",P(12,Y,540),P(447,Y,373),6,7);
    A.C("dark",233,233,612,32,12);
    A.C("steel",233,233,634,20,26);
    A.C("zinc",233,233,649,43,8);
    for(int D:{-1,1})
    {
        A.Beam("dark",P(0,-519,528),P(D*447,-519,357),14,24);
        A.Beam("rust",P(0,-529,528),P(D*447,-529,357),6,8);
        A.B("face_steel",D*452,0,351,17,1032,17);
        A.Beam("zinc",P(D*452,-371,352),P(D*430,-371,313),11);
        A.B("zinc",D*430,-371,176,11,11,275);
        for(int Z:{59,196,298}) A.B("dark",D*426,-371,Z,24,21,8);
        A.B("face_steel",D*423,0,113,26,456,10);
        A.B("face_wood",D*427,0,252,29,463,14);
        A.B("face_zinc",D*267,-491,114,204,39,10);
        A.B("rust",D*223,-660,31,20,20,49);
        A.Beam("steel",P(D*223,-660,214),P(D*223,-576,304),9);
        A.B("dark",D*122,-479,142,15,18,278);
        for(int Z:{37,212}) A.B("brass",D*122,-490,Z,9,6,9);
    }
    A.B("steel",0,-676,278,485,13,14);
    for(int I=-5;I<=5;++I) A.Beam("rust",P(I*46,-476,342),P(I*46,-674,289),5);
    if(Type==2)
    {
        // Large clinic marker above the canopy, visible over the field.
        A.B("bone",0,-477,422,115,12,115);
        A.B("painted",0,-485,422,95,6,31);
        A.B("painted",0,-486,422,31,6,95);
    }
    else if(Type==1)
    {
        for(int D:{-1,1}) A.Louvres(D*82,-479,408,129,4);
    }
    else
    {
        A.Louvres(0,-479,416,116,5);
        for(int D:{-1,1})
        {
            A.B("wood",D*390,-485,185,36,18,140);
            for(int Z:{135,232}) A.B("rust",D*390,-498,Z,38,9,11);
        }
    }
}

static void Lodge(UWorld* W,int N,int Type)
{
    FRoom A(W,3070,N);
    Porch(A,Type);
    A.Portal(0,-462,420,376,"face_wood",105,FIntRect(175,123,359,249));
    if(Type!=0) A.B("face_wood",0,460,185,840,22,380,true);
    for(int J=-11;J<=11;++J) A.B("wood",J*36,0,1,35,910,9,true);
    for(int D:{-1,1})
    {
        A.B("concrete_dark",D*419,0,32,26,934,70,true);
        A.B("face_wood",D*410,0,92,20,913,64,true);
        A.B("face_wood",D*410,0,305,20,913,139,true);
        for(int S:{-1,1}) A.B("face_wood",D*410,S*336,180,20,246,117,true);
        A.Sash(P(D*408,0,180),P(0,432,0),P(0,0,116),6,2,true,"face_steel",6,25);
        A.B("face_zinc",D*215,0,446,491,1030,26,true,FRotator(0,0,D*21));
        // Staggered laps stop at the window reveals. The bottom of each board
        // projects outward while the top beds into the timber sheathing.
        for(int J=0;J<14;++J)
        {
            const int Z=16+26*J;
            const bool AtWindow=Z>=120 && Z<=250;
            const FRotator FrontLap(-7,0,0),SideLap(0,0,-7*D);
            if(AtWindow)
            {
                A.B("face_wood",D*154,-475,Z,47,6,26,false,FrontLap);
                A.B("face_wood",D*384,-475,Z,40,6,26,false,FrontLap);
            }
            else A.B("face_wood",D*267,-475,Z,273,6,26,false,FrontLap);
            if(Type==0 && Z>=120 && Z<=276)
                A.B("face_wood",D*292,473,Z,225,6,26,false,FRotator(7,0,0));
            else A.B("face_wood",D*203,473,Z,404,6,26,false,FRotator(7,0,0));
            if(Z>70)
            {
                if(AtWindow)
                    for(int S:{-1,1}) A.B("face_wood",D*422,S*337,Z,6,232,26,false,SideLap);
                else A.B("face_wood",D*422,0,Z,6,905,26,false,SideLap);
            }
        }
        for(int S:{-1,1})
        {
            if(D==1)
            {
                A.B("face_wood",0,S*460,406,590,21,86);
                A.B("face_wood",0,S*460,467,304,21,52);
            }
            A.B("face_steel",D*408,S*460,188,24,29,376);
            A.B("face_zinc",D*421,S*459,184,8,22,365);
            for(int H:{78,182,282,350}) A.B("brass",D*427,S*459,H,5,7,6);
        }
        A.Window(D*267,-469,186,184,126,3,2);
        A.C("dark",D*223,-660,142,7,284,true);
    }
    for(int I=-2;I<=2;++I) A.B("dark",0,I*201,366,820,14,19);
    A.B("oxblood",0,-560,311,480,240,13,false,FRotator(15,0,0));
    A.C("steel",233,233,525,27,199);
    A.Solar(-215,0,474,333,650,-21);
    A.Light(0,-542,229,3650,536);
    A.Crate(-329,-589,0);
    A.Lamp(0,22,350,22000);
    A.Desk(0,388,258);
    if(Type!=0) A.Board(0,436,190);
    A.Rack(-259,404,213,4,Type==2);
    if(Type!=0)
    {
        A.B("rust",0,0,7,325,376,2);
        for(int S:{-1,1}) A.B("canvas",S*145,0,8.4,6,345,1);
    }
    if(Type==0)
    {
        // A window above the writing desk looks out over the next porch.
        A.B("face_wood",0,460,57,840,22,116,true);
        A.B("face_wood",0,460,324,840,22,112,true);
        A.Sash(P(0,460,191),P(344,0,0),P(0,0,154),3,2,true,"face_wood",8,27);
        for(int D:{-1,1})
        {
            A.B("face_wood",D*296,460,191,248,22,154,true);
            A.B("face_wood",0,460,190+D*78,364,42,12);
        }
        A.B("wood",0,460,369,840,24,20);
        A.B("brass",0,437,287,388,7,7);
        for(int I=0;I<7;++I)
        {
            A.B(I%2?"bone":"rust",-159+I*10,430,194,12,8,166);
            A.B("wood",51+I*10,403,111,9,24,35-I*2);
        }
        // High-detail joinery and cloth share the same room pivot as the collision furniture.
        auto* Props=NewObject<UStaticMeshComponent>(A.Owner);
        Props->SetupAttachment(A.Owner->GetRootComponent());
        Props->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Game/0_/Farmstead/SM_Lodge.SM_Lodge")));
        Props->SetCollisionProfileName(TEXT("NoCollision"));
        Props->SetCanEverAffectNavigation(false);
        Props->SetGenerateOverlapEvents(false);
        Props->SetVisibleInRayTracing(false);
        Props->RegisterComponent();
        A.B("dark",0,299,47,52,48,7,true);
        A.Light(-246,-14,195,7200,344);
        A.Light(0,346,205,5400,267);
        A.Light(295,-166,231,6200,358);
        A.Light(-317,-260,167,2350,268);
        A.C("dark",316,377,289,2,185);
        A.C("rust",316,377,195,25,29);
        A.C("warm",316,377,179,22,5);
        A.Light(316,377,164,4800,225);
        for(int I=0;I<4;++I)
        {
            A.B("brass",388,43*I-36,194,7,38,48);
            A.B("paper",383,43*I-36,194,4,30,40);
        }
        A.Bed(305,301,6,false);
        A.Desk(-271,-245,205);
        A.C("wood",-246,-14,80,74,10,true);
        A.C("steel",-246,-14,41,15,76,true);
        for(int D:{-1,1}) A.C("wood",-246,D*112-14,28,27,47,true);
        A.Crate(294,122,5);
        A.B("wood",294,122,111,74,66,31);
        A.C("dark",293,122,129,27,3);
        A.C("rust",293,122,132,8,3);
        A.Rack(278,-371,180,3);
    }
    else if(Type==1)
    {
        for(int D:{-1,1})
        {
            for(int H:{6,146}) A.Bed(D*315,78,H,false);
            for(int I=0;I<6;++I) A.B("brass",D*315,-31,32+I*24,61,7,6);
            A.Rack(D*255,-360,217,4);
        }
    }
    else
    {
        for(int D:{-1,1})
        {
            A.Bed(D*311,61,5,true);
            A.C("steel",D*234,161,113,4,217);
            A.B("glass",D*234,161,188,24,12,42);
            A.Rack(D*277,-333,182,4,true);
        }
        // Move the second clinic marker off the new window to the path side.
        A.B("rust",-429,-335,179,9,104,104);
        for(int D:{0,1}) A.B("bone",-436-D,-335,179,8,D?20:85,D?85:20);
    }
}
static void Salvage(UWorld* W)
{
    FRoom A(W,-3030,-912);
    // Rolled-up loading shutter and upper ventilation band on the workshop.
    A.B("dark",0,-948,367,456,26,169);
    for(int I=0;I<10;++I) A.B("zinc",0,-966,295+I*16,427,12,10);
    A.B("rust",0,-969,465,490,67,54);
    for(int D:{-1,1})
    {
        A.B("steel",D*228,-952,224,23,29,431);
        for(int J=0;J<5;++J)
            A.B("straw",D*228,-971,44+J*32,24,6,12,false,FRotator(0,0,-28*D));
        A.Louvres(D*495,-944,387,343,8);
        for(int I=0;I<4;++I)
        {
            const int X=D*(288+I*138);
            A.B("face_steel",X,-944,140,9,18,267);
            A.B("face_zinc",X,-954,140,4,6,265);
            for(int Z:{28,110,254}) A.B("brass",X,-958,Z,6,4,6);
            if(I>0) for(int J=1;J<=3;++J)
                A.B("face_steel",X-D*J*34,-940,140,4,7,267);
        }
        A.B("face_zinc",D*488,-947,279,507,28,11);
        A.B("rust",D*720,-948,250,21,22,489);
        for(int I=0;I<15;++I)
        {
            const int Y=-879+I*125;
            if(D<0 || FMath::Abs(Y)>414)
            {
                A.B("face_steel",D*776,Y,257,12,16,516);
                for(int H:{47,264,468}) A.B("face_zinc",D*785,Y,H,8,24,13);
            }
        }
    }
    A.B("dark",0,-943,518,1551,26,25);
    for(int S:{-1,1})
    {
        A.Beam("rust",P(0,-992,732),P(S*818,-992,513),16,24);
        A.Beam("steel",P(S*385,-946,521),P(S*149,-946,674),16);
        A.Beam("steel",P(S*389,-954,519),P(S*389,-954,612),14);
        A.Beam("rust",P(1009,S*420,240),P(820,S*420,390),15);
    }
    A.B("dark",0,-945,604,19,32,183);
    A.Portal(0,-927,775,523,"painted",210);
    A.Portal(0,927,775,523,"painted",157);
    A.B("painted",-765,0,257,22,1850,532,true);
    A.B("concrete_dark",0,0,0,1540,1860,10,true);
    for(int S:{-1,1})
    {
        A.B("painted",762,S*669,257,23,524,531,true);
        A.B("steel",762,0,463,28,843,125,true);
        A.B("steel",S*177,0,6,8,1840,2);
        A.B("chalk",S*201,0,6,5,1810,2);
        A.Rack(S*447,870,419,6);
        for(int I=-2;I<=2;++I)
        {
            A.B("steel",S*749,I*434,263,26,24,532);
            A.Beam("steel",P(S*750,I*434,455),P(S*501,I*434,526),13);
        }
        A.Lamp(0,S*475,424,35000);
    }
    // Low service bench and racked tools flank the through lane.
    A.B("steel",-684,-482,47,116,629,87,true);
    A.B("wood",-678,-482,96,141,645,12,true);
    A.B("dark",-736,-482,201,20,630,191);
    for(int I=-6;I<=6;++I)
    {
        int N=-482+I*44;
        A.B("zinc",-720,N,215,9,8,68+I*4);
        A.B("brass",-718,N,245+I*2,9,27,13);
        A.B("rust",-717,N,183-I*2,11,12,23);
        A.B("painted",-623,N,56,9,41,57);
        A.B("brass",-616,N,73,6,22,6);
        A.B("chalk",-241,N,7,54,10,2,false,FRotator(0,35,0));
    }
    A.B("steel",-701,-482,312,104,653,11);
    A.B("warm",-662,-482,304,11,568,6);
    A.Light(-604,-510,254,13500,512);
    for(int N:{-762,-683,-330})
    {
        A.C("oxblood",-682,N,126,24,46);
        A.C("zinc",-682,N,151,23,6);
    }
    A.B("canvas",880,0,377,317,927,9,false,FRotator(0,0,15));
    for(int J:{-420,420}) A.C("rust",1010,J,174,7,348,true);
    for(int I=-2;I<=2;++I) A.B("steel",0,I*434,520,1510,23,24);
    for(int X:{-623,90})
    {
        A.B("chalk",X,24,209,35,48,416,true);
        for(int I=0;I<4;++I) A.B("dark",X,24,31+I*30,37,49,15);
    }
    A.B("straw",-266,24,414,821,61,63,true);
    A.B("rust",-321,24,366,120,79,48);
    for(int D:{-1,1}) A.C("steel",-321+D*11,24,295,3,106);
    A.C("brass",-321,24,235,25,26);
    A.B("wood",-329,24,49,203,138,23,true);
    for(int D:{-1,1}) for(int T:{-1,1}) A.C("rubber",-329+D*84,24+T*53,23,18,40);
    for(int J=-6;J<=6;++J)
        A.B(J%2?"olive":"steel",-325+J*11,24,111,12,94,97,true,FRotator(45,0,0));
    for(int D:{-1,1}) A.B("brass",-325+D*81,24,111,25,59,59);
    A.Desk(-470,553,422);
    A.B("dark",-470,607,213,441,17,205,true);
    for(int I=0;I<12;++I)
    {
        int X=-639+I*30;
        A.B("zinc",X,592,210,5,6,51+I*5);
        A.B("brass",X,592,237+I*2,15,6,17);
    }
    A.Lamp(-451,456,323);
    for(int I=0;I<5;++I) A.Crate(-645,-750+I*118,6);
    A.Rack(499,-387,367,4);
    A.Desk(476,572,354);
    A.Board(452,643,203);
}

static void Museum(UWorld* W)
{
    FRoom A(W,-620,3640);
    A.Portal(0,-815,1080,604,"face_concrete",152,FIntRect(354,380,958,522));
    // A riveted entrance hood carries a relief of the bridge in the gallery.
    // Restrict all projecting parts to the central bay, west of the stairs.
    A.B("steel",0,-875,319,486,121,18);
    A.B("rust",0,-937,318,490,11,29);
    A.B("slate",0,-835,449,518,16,192);
    A.B("brass",0,-852,421,470,10,7);
    for(int D:{-1,1})
    {
        A.Beam("dark",P(D*220,-831,403),P(D*220,-928,322),11);
        A.B("concrete_dark",D*182,-836,148,39,23,295);
        A.B("oxblood",D*182,-851,209,41,8,52);
        for(int J=0;J<6;++J) A.B("zinc",D*(32+J*35),-946,319,6,8,6);
        A.B("bone",D*102,-854,451,19,10,104);
        A.Beam("brass",P(D*102,-855,503),P(D*232,-855,421),6);
        for(int J=0;J<6;++J)
        {
            A.Beam("brass",P(D*J*17,-855,439+J*J*1.78),
                   P(D*(J+1)*17,-855,439+(J+1)*(J+1)*1.78),6);
            if(J>0) A.B("zinc",D*J*17,-851,430+J*J*.89,4,7,18+J*J*1.78);
        }
        A.B("rust",D*685,-835,99,763,16,30);
        for(int J=0;J<4;++J) A.B("steel",D*(465+J*155),-836,269,10,22,87);
    }
    A.B("concrete_dark",0,0,0,2160,1630,10,true);
    A.B("face_concrete",0,807,296,2160,24,602,true);
    A.B("face_concrete",0,0,592,2160,1630,24,true);
    for(int S:{-1,1})
    {
        A.B("face_concrete",S*1068,0,296,24,1630,602,true);
        A.B("oxblood",S*1054,0,271,8,1630,42);
        A.B("rust",S*730,-836,342,540,171,17,false,FRotator(11,0,0));
        A.Window(S*656,-822,451,604,142,9,2);
        // Precast piers finish the window ends and flank the bridge relief.
        for(int E:{306,1013})
        {
            A.B("face_ashlar",S*E,-831,311,43,16,553);
            for(int H:{41,354,557}) A.B("face_concrete",S*E,-833,H,55,15,17);
        }
        for(int J=0;J<6;++J)
        {
            const int X=S*(386+J*108);
            A.B("face_concrete",X,-829,173,105,12,108);
            for(int D:{-1,1}) A.B("slate",X+D*34,-836,206,6,4,6);
        }
        for(int J=-3;J<=3;++J)
        {
            A.B("face_concrete",S*1088,J*226,282,22,38,566);
            A.B("face_ashlar",S*1093,J*226,72,29,62,131);
        }
        A.B("face_ashlar",S*666,-839,582,816,36,27);
        A.Lamp(S*621,0,397,32000);
        for(int T:{-1,1})
        {
            A.B("concrete_dark",S*544,T*487,289,61,62,590,true);
            A.B("oxblood",S*544,T*487,301,65,67,49);
            A.B("steel",0,T*487,545,2150,42,54);
        }
        A.B("chalk",S*374,0,6,5,573,1);
        A.B("chalk",0,S*287,6,749,5,1);
    }
    A.Light(0,-765,230,11000,520);
    A.Lamp(0,0,400,35000);
    A.B("wood",0,0,53,556,247,97,true);
    A.B("cell",0,0,103,562,251,7);
    A.B("glass",0,0,193,566,253,178,true);
    A.B("steel",0,0,283,568,255,6);
    for(int S:{-1,1}) for(int T:{-1,1}) A.B("brass",S*280,T*124,192,6,6,185);
    // Brooklyn Bridge miniature, twin arch piers and suspended roadway.
    A.B("slate",0,0,153,523,55,10);
    for(int S:{-1,1})
    {
        for(int Y:{-40,0,40}) A.B("silt",S*126,Y,179,32,13,146);
        A.B("silt",S*126,0,244,35,107,24);
        for(int D:{-1,1})
        {
            A.Beam("brass",P(S*125,D*39,254),P(S*260,D*39,155),3);
            for(int I=0;I<10;++I)
            {
                double X=I*12.6,Z=164+.56*I*I*1.6;
                A.Beam("brass",P(S*X,D*39,Z),P(S*(X+12.6),D*39,164+.896*(I+1)*(I+1)),2.6);
                A.B("zinc",S*X,D*39,(Z+153)/2,1.8,2,Z-153);
            }
        }
    }
    for(int I=-2;I<=2;++I)
    {
        int X=I*351;
        A.B("wood",X,716,57,318,134,104,true);
        A.B("glass",X,716,209,317,134,204,true);
        A.B("steel",X,716,316,326,147,12);
        A.Lamp(X,665,303,5500);
        A.B("paper",X,642,91,80,3,22);
    }
    for(int I=0;I<6;++I) A.B("bone",0,708,124+I*24,99-I*15,87-I*14,26);
    A.C("brass",0,708,269,3,44);
    A.B("rust",351,703,150,120,74,80);
    for(int S:{-1,1}) A.B("bone",351+S*41,703,150,12,78,83);
    for(int J=-3;J<=3;++J) A.B("brass",-351+J*21,706,140-J*J*2,20,83,61-J*J*4,false,FRotator(0,0,J*11));
    for(int D:{-1,1})
    {
        A.B("zinc",-1021,D*75,166,41,144,318,true);
        A.B("cell",-998,D*75,219,9,115,138);
        A.B("rust",-996,D*75,77,14,144,21);
    }
    // Recovered station clock, fixed above the west-side subway doors.
    for(int I=0;I<2;++I)
    {
        double Size=I?1.38:1.56;
        A.Batch(I?TEXT("bone"):TEXT("brass"),true)->AddInstance(
            FTransform(FRotator(0,0,90),P(-1043+I*10,0,421),FVector(Size,Size,.12)));
    }
    for(int I=0;I<12;++I)
    {
        double Angle=I*PI/6;
        A.B("dark",-1024,55*FMath::Sin(Angle),421+55*FMath::Cos(Angle),4,5,13,false,FRotator(-I*30,0,0));
    }
    A.Beam("dark",P(-1019,0,421),P(-1019,31,453),6);
    A.Beam("dark",P(-1019,0,421),P(-1019,-24,439),8);
    A.Light(-899,0,406,11000,355);
    A.Desk(762,-245,317);
    A.Board(758,-187,179);
}
static void Command(UWorld* W)
{
    FRoom A(W,2210,3635,1534);
    // Set the sun baffles above the landing. Neither mast nor guys cross
    // the mill stacks on the west edge or the projecting gallery handrail.
    A.B("rust",0,-574,403,1600,28,18);
    for(int X=-720;X<=720;X+=144)
        A.Beam("steel",P(X,-521,360),P(X,-593,408),10);
    A.B("steel",336,98,471,158,161,36);
    A.B("zinc",336,98,694,12,12,432);
    for(int D:{-1,1})
    {
        A.Beam("dark",P(336,98,751),P(336+D*235,98+D*138,456),5);
        A.B("dark",336+D*235,98+D*138,465,37,37,23);
    }
    // Only the east end is exposed. The west end meets the elevator tower.
    A.B("dark",763,244,276,14,287,107);
    for(int I=0;I<6;++I) A.B("zinc",777,244,236+I*16,19,270,8);
    A.B("steel",336,98,864,17,264,15);
    for(int J=0;J<6;++J)
        A.B("zinc",336,217-48*J,873,199-J*18,7,8);
    A.B("dark",-288,198,500,375,271,109);
    A.B("rust",-288,198,560,391,286,18);
    A.Louvres(-288,59,501,365,6);
    A.B("oxblood",0,0,-46,1520,1040,92,true);
    A.B("face_steel",0,0,430,1630,1160,47,true);
    A.B("painted",0,509,202,1520,22,409,true);
    for(int D:{-1,1})
    {
        A.B("painted",D*748,0,201,24,1030,405,true);
        A.B("face_steel",D*741,0,385,33,1032,36);
        for(int J=-4;J<=4;++J)
        {
            if(D>0 && J>=1 && J<=3) continue;
            A.B("face_zinc",D*763,J*116,204,9,11,381);
            for(int H:{48,324}) A.B("face_steel",D*768,J*116,H,7,20,14);
        }
        A.Lamp(D*390,4,365,23500);
        A.B("steel",D*390,0,390,6,6,59);
    }
    // Landing axis is E=2040, leaving a 224 cm clear opening.
    for(int D:{-1,1})
    {
        int L=D<0?-760:-52,R=D<0?-288:760;
        A.B("steel",(L+R)/2,-509,40,R-L,22,80,true);
        A.Sash(P((L+R)/2.,-509,220),P(R-L,0,0),P(0,0,280),D<0?4:7,2,true,"face_zinc",8,22);
        A.B("steel",-170+D*118,-509,181,12,32,362,true);
        A.B("steel",(L+R)/2,-509,94,R-L,27,12);
    }
    A.B("dark",0,-509,387,1520,31,55,true);
    A.B("warm",-170,-527,334,120,17,8);
    // Relief dispatch map with brass route and illuminated checkpoints.
    A.B("wood",-730,0,188,14,547,249);
    A.B("slate",-720,0,188,8,517,224);
    for(int I=-5;I<=5;++I) A.B("steel",-714,I*45,188,4,3,211);
    for(int I=-2;I<=2;++I) A.B("steel",-714,0,188+I*42,4,490,3);
    for(int I=-3;I<=3;++I)
    {
        int Z=192+(I%3)*29;
        A.B("warm",-704,I*69,Z,6,12,12);
        if(I<3) A.Beam("brass",P(-709,I*69,Z),P(-709,I*69+69,192+((I+1)%3)*29),6);
    }
    A.Light(-596,0,273,9000,384);
    A.Desk(-493,384,421);
    A.Rack(480,441,418,5);
    A.Board(0,477,182);
    for(int I=-1;I<=1;++I)
    {
        int X=-490+I*103;
        A.B("steel",X,389,142,91,25,81);
        A.B("channel",X,375,146,80,6,56);
        for(int J=-4;J<5;++J) A.B("brass",X+J*7,370,142,4,3,9+(I+J+7)*7%31);
        A.B("tread",X,354,96,71,20,5);
    }
    A.B("steel",67,40,44,453,296,88,true);
    A.B("wood",67,40,93,480,324,13,true);
    A.B("cell",67,40,101,461,303,5);
    for(int I=-2;I<=2;++I)
    {
        A.B("wood",67+I*86,-111,48,81,12,66);
        A.B("brass",67+I*86,-119,66,29,6,5);
        A.B("warm",67+I*86,-118,80,47,4,3);
        A.B("wood",67+I*86,191,48,81,12,66);
        A.B("brass",67+I*86,199,66,29,6,5);
        A.B("warm",67+I*86,198,80,47,4,3);
    }
    FRandomStream City(18);
    for(int I=-8;I<=8;++I) for(int J=-5;J<=5;++J)
    {
        if(I==J || J==1) continue;
        int H=City.RandRange(3,24);
        A.B("silt",67+I*26,40+J*26,103+H*.5,20,21,H);
    }
    A.B("warm",67,66,107,431,4,5);
    for(int X:{-88,16,173}) A.C("warm",X,66,132,4,55);
    for(int S:{-1,1})
    {
        A.B("brass",67+S*255,40,1,5,368,2);
        A.B("brass",67,40+S*184,1,510,5,2);
    }
    A.B("dark",0,50,335,376,22,13);
    A.B("warm",0,50,326,361,17,7);
    A.Light(60,28,295,12000,416);
    for(int D:{-1,1}) A.C("steel",D*157,50,367,3,74);
}

// East wing is a service room below the gallery, with a central load-bearing core.
static void Utilities(UWorld* W)
{
    FRoom A(W,2570,3750);
    A.Portal(0,-795,764,563,"face_concrete");
    // Supply and return risers. Keep both gauges outside the clear opening.
    for(int S:{-1,1})
    {
        const int X=S*381;
        for(int J:{158,574,694})
        {
            A.B("face_concrete",S*J,-810,276,23,13,536);
            for(int H:{42,290,537}) A.B("face_steel",S*J,-820,H,29,9,14);
        }
        A.B("face_zinc",X,-817,327,407,28,10);
        A.B("face_concrete",S*440,-815,40,640,22,64);
        A.Louvres(X,-812,414,365,9);
        A.B("dark",X,-817,187,158,27,171);
        A.B("zinc",X,-838,193,144,18,140);
        A.Disc("steel",X,-853,213,46,17);
        A.Disc("bone",X,-864,213,39,8);
        A.Beam("dark",P(X,-870,213),P(X+24*S,-870,230),6);
        A.B("channel",X,-850,148,118,9,13);
        A.B("rust",X+S*218,-830,274,26,33,514);
        A.B("steel",X+S*143,-836,166,135,23,21);
        for(int H:{65,179,307,504}) A.B("zinc",X+S*218,-829,H,45,51,15);
    }
    A.B("face_concrete",0,784,277,1528,22,568,true);
    A.B("face_concrete",752,0,277,24,1590,568,true);
    A.B("painted",-752,0,277,24,1590,568,true);
    A.B("face_concrete",0,0,563,1528,1590,26,true);
    A.B("tread",0,0,1,1528,1590,8,true);
    A.Lamp(0,-250,379,33500);
    A.Lamp(0,450,380,32100);
    A.Desk(0,703,420);
    A.Board(0,757,190);
    for(int S:{-1,1})
    {
        A.Rack(S*471,-634,352,5);
        for(int I=0;I<3;++I)
        {
            int X=S*509,Y=-261+I*343;
            A.C(S<0?"olive":"zinc",X,Y,186,122,366,true);
            for(int H:{37,272,348}) A.C("dark",X,Y,H,126,14);
            A.C("rust",X,Y,426,16,154);
            A.B("channel",X-S*123,Y,154,13,14,174);
            A.B("warm",X-S*128,Y,124,9,8,96);
        }
        A.B("rust",S*509,62,500,29,1264,25);
    }
}

static void ArchLights(FKit& K,int E,int N,bool Fan)
{
    // Rectangular lights sit below the twelve chords of the arched truss.
    // Stepped tin closures fill the sloping heads without extending glass
    // beyond the arch or placing a breakable pane behind the fan housing.
    constexpr double X[]={0,107,185,261.63,320.43,357.39,370};
    constexpr double H[]={635,618,585.43,526.63,450,360.76,265};
    if(Fan)
    {
        K.Sash(P(E,N,318),P(214,0,0),P(0,0,106),2,1,true);
        K.Sash(P(E,N,601.5),P(214,0,0),P(0,0,33),2,1,true);
    }
    else K.Sash(P(E,N,441.5),P(214,0,0),P(0,0,353),2,3,true);
    for(int D:{-1,1})
    {
        for(int I=0;I<6;++I)
        {
            const double Width=X[I+1]-X[I],Top=H[I+1];
            if(I>0 && I<5)
                K.Sash(P(E+D*(X[I]+Width/2),N,(265+Top)/2),P(Width,0,0),
                       P(0,0,Top-265),1,Top>490?2:1,true,"face_steel",4,10);
            const int Count=FMath::CeilToInt((H[I]-Top)/10.);
            for(int J=0;J<Count;++J)
            {
                const double Span=Width*(1.-J/double(Count));
                const double Step=(H[I]-Top)/Count;
                K.B("face_steel",E+D*(X[I]+Span*.5),N,Top+(J+.5)*Step,Span,7,Step);
            }
        }
    }
}

static void Hothouse(FKit& K,int E)
{
    constexpr int N=-4060,L=3660,R=370;
    // Exhaust fan and its safety grille sit entirely in the arch. The full
    // doorway, growing shelves and original strip light stay open beneath.
    constexpr int Front=N-L/2, FanZ=478;
    K.B("steel",E,Front-10,FanZ,214,19,214);
    K.Disc("zinc",E,Front-25,FanZ,101,14);
    K.Disc("dark",E,Front-34,FanZ,92,9);
    for(int J=0;J<6;++J)
    {
        const double Angle=J*PI/3;
        K.B("zinc",E+49*FMath::Cos(Angle),Front-42,FanZ+49*FMath::Sin(Angle),
            77,9,29,false,FRotator(0,0,-J*60+14));
    }
    K.Disc("brass",E,Front-51,FanZ,22,13);
    for(int I=-3;I<=3;++I)
        K.B("steel",E+24*I,Front-60,FanZ,4,6,2*FMath::Sqrt(101.*101-24.*24*I*I));
    K.B("rust",E,Front-63,FanZ,209,8,5);
    for(int D:{-1,1})
    {
        K.Beam("steel",P(E+D*103,Front-8,FanZ-103),P(E+D*270,Front-8,520),11);
        K.B("steel",E+D*103,Front-11,324,10,16,118);
        K.B("zinc",E+D*274,Front-9,169,9,14,199);
        K.B("steel",E+D*377,N,95,13,L,14);
        K.B("channel",E+D*382,N,76,12,L,10);
        for(int J=-5;J<=5;J+=2)
        {
            const int Y=N+305*J;
            K.B("rust",E+D*380,Y,88,21,24,54);
            K.B("brass",E+D*391,Y,87,6,10,11);
        }
        K.B("steel",E+D*185,N,586,9,L,10);
        K.B("steel",E+D*320,N,450,9,L,10);
    }
    // Two or three bands identify the seedling line from across the yard.
    K.B("dark",E+193,Front-7,245,142,12,45);
    for(int J=0;J<(E<-3000?2:3);++J)
        K.B("straw",E+158+J*34,Front-16,245,21,11,36,false,FRotator(0,0,-17));
    K.B("rust",E-255,Front-16,151,132,29,65);
    K.B("channel",E-255,Front-34,156,108,12,33);
    K.B("brass",E-216,Front-44,155,12,8,19);
    K.Beam("steel",P(E-255,Front-21,126),P(E-255,Front-21,81),9);
    K.Beam("steel",P(E-255,Front-21,81),P(E-372,Front-4,81),9);
    K.B("concrete",E,N,5,745,L,12,true);
    for (int D:{-1,1})
    {
        K.B("face_concrete",E+D*R,N,53,21,L,110,true);
        K.Sash(P(E+D*R,N,186.5),P(0,L,0),P(0,0,157),24,1,true,"face_zinc",5,11);
        K.B("dark",E+D*R,N,265,13,L,13);
        K.B("dark",E+D*199,N,67,136,L-170,126,true);
        for (int H:{134,223})
        {
            K.B("wood",E+199*D,N,H,144,L-165,15);
            UStaticMesh* Seedling=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/PolygonFarm/Meshes/Plants/SM_Prop_Cabbage_01_M.SM_Prop_Cabbage_01_M"));
            if (Seedling)
            {
                auto* Tray=K.Batch(TEXT("Nursery"),false,false,Seedling);
                for (int J=-32;J<=32;++J) for (int Q:{-1,1})
                    Tray->AddInstance(FTransform(FRotator(0,J*53,0),P(E+199*D+Q*33,N+J*52,H+10-Seedling->GetBoundingBox().Min.Z*1.65),FVector(1.65)));
            }
        }
        for (int End:{-1,1})
        {
            K.Sash(P(E+D*248,N+End*L/2,167.5),P(244,0,0),P(0,0,195),2,2,true);
            K.B("dark",E+D*126,N+End*L/2,133,13,17,270,true);
            K.B("face_zinc",E+D*249,N+End*L/2,35,241,21,70,true);
            for(int J=-2;J<=2;++J)
                K.B("face_steel",E+D*(249+J*46),N+End*(L/2+11),35,7,7,68);
        }
    }
    ArchLights(K,E,Front,true);
    ArchLights(K,E,N+L/2,false);
    for (int I=0;I<12;++I)
    {
        const double A=I*PI/12.,B=(I+1)*PI/12.;
        const FVector Start=P(E+R*FMath::Cos(A),N,265+R*FMath::Sin(A));
        const FVector End=P(E+R*FMath::Cos(B),N,265+R*FMath::Sin(B));
        K.Sash((Start+End)/2,P(0,L,0),End-Start,12,1,true,"face_steel",7,9);
    }
    for (int J=-6;J<=6;++J)
    {
        int Y=N+J*305;
        for (int S:{-1,1}) K.B("steel",E+S*R,Y,134,12,10,268);
        for (int I=0;I<12;++I)
        {
            double A=I*PI/12.,B=A+PI/12.;
            K.Beam("steel",P(E+R*FMath::Cos(A),Y,265+R*FMath::Sin(A)),
                   P(E+R*FMath::Cos(B),Y,265+R*FMath::Sin(B)),14);
        }
        K.B("steel",E,Y,265,R*2,9,9);
        K.B("warm",E,Y,360,180,13,9);
        if (J%3==0) K.Light(E,Y,305,15300,834);
    }
    K.B("steel",E,N,636,17,L,13);
    K.Crate(E+231,N-L/2-78,0);
}

static void Windmill(UWorld* W,int E)
{
    FKit K(Assembly(W,P(E,-8680,0)));
    for(int H:{169,620,1161}) K.C("steel",0,0,H,25,14);
    K.B("dark",0,53,1216,91,57,55);
    K.B("zinc",0,32,1264,92,113,9);
    for(int I=-2;I<=2;++I) K.B("bone",0,83,1217+I*9,75,9,4);
    K.C("concrete",0,0,61,76,143,true);
    K.C("bone",0,0,637,21,1180,true);
    K.B("steel",0,0,1220,80,157,80);
    auto* Rotor=Assembly(W,P(E,-8770,1220));
    FKit R(Rotor);
    R.B("bone",0,0,0,58,58,58);
    for (int I=0;I<3;++I)
    {
        double A=I*2*PI/3;
        R.Beam("bone",P(0,0,0),P(178*FMath::Cos(A),0,178*FMath::Sin(A)),33,16);
        R.Beam("bone",P(178*FMath::Cos(A),0,178*FMath::Sin(A)),P(331*FMath::Cos(A),0,331*FMath::Sin(A)),19,10);
    }
    FTimerHandle Handle;
    W->GetTimerManager().SetTimer(Handle,FTimerDelegate::CreateWeakLambda(Rotor,[Rotor]()
    {
        Rotor->AddActorLocalRotation(FRotator(0,0,1.4));
    }),1.f/30,true);
}

// A single box defines both faces and the clean top edge. Keep the forklift
// apron clear on both sides. The lab ramp and the truck lane are farther east/west.
static void FreightDivider(FKit& K)
{
    constexpr int E=1280,N=-7080;
    K.B("concrete",E,N,54.5,350,36,111,true);
    for (int D:{-1,1})
    {
        const double Face=N+D*18.5;
        K.B("concrete_dark",E,Face,13,350,1,26);
        K.B("oxblood",E,Face,80,350,1,36);
        for (int X:{-153,-116,116,153}) K.B("bone",E+X,Face+D,80,13,1,34,false,FRotator(0,0,D*26));
        for (int X:{-132,132})
        {
            K.B("dark",E+X,Face+D,40,44,2,12);
            K.B("brass",E+X,Face+D*2,42,38,1,3);
        }
        K.B("rust",E+D*171,N,54,8,39,109);
        K.B("steel",E+D*171,N,109,8,39,2);
    }
}

// Pressed metal numerals are part of the assembly, so they also read at a
// distance without a text-render component or a separate font material.
static void BayNumber(FKit& K,int E,int N,int Z)
{
    K.B("dark",E,N,Z,357,18,202);
    K.B("oxblood",E,N-11,Z,341,8,186);
    for (int D:{-1,1})
    {
        K.B("bone",E-69+D*49,N-18,Z,19,6,137);
        K.B("bone",E-69,N-18,Z+D*63,96,6,17);
        for (int T:{-1,1}) K.B("zinc",E+D*153,N-17,Z+T*77,6,4,6);
    }
    K.B("bone",E+99,N-18,Z,19,6,143);
    K.B("bone",E+74,N-18,Z-21,113,6,18);
    K.Beam("bone",P(E+25,N-18,Z-21),P(E+83,N-18,Z+65),7,17);
}

static void HeaderTank(FKit& K,FKit& Frame)
{
    // The original filter drum sits astride the transfer truss. Carry the
    // header tank down to the archive roof on four braced steel legs.
    constexpr int E=-895,N=3600;
    for (int D:{-1,1})
    {
        for (int T:{-1,1})
        {
            const int X=E+D*208,Y=N+T*170;
            Frame.B("steel",X,Y,1581,28,32,1282);
            K.B("concrete_dark",X,Y,987,83,87,91);
            for (int Z:{1035,1660,2170}) K.B("rust",X,Y,Z,46,53,24);
            K.Beam("dark",P(X,Y,1050),P(E-D*208,Y,1660),17);
            K.Beam("steel",P(X,Y,1940),P(E+D*309,N+T*225,2230),23);
        }
        K.B("dark",E,N+D*170,1660,480,34,32);
    }
    Frame.C("dark",E,N,2240,390,34);
    K.C("tread",E,N,2262,386,10);
    // A flared riveted shell with a narrow repair belt around the equator.
    Frame.C("painted",E,N,2516,290,508);
    K.C("oxblood",E,N,2380,293,75);
    for (int H:{2290,2416,2592,2765}) K.C("zinc",E,N,H,298,11);
    for (int J=0;J<5;++J) K.C(J%2?"steel":"zinc",E,N,2780+J*16,312-J*52,19);
    for (int I=0;I<16;++I)
    {
        const double A=I*PI/8;
        auto Rim=[&](double R,double Z,double Step=0.)
        {
            return P(E+R*FMath::Cos(A+Step),N+R*FMath::Sin(A+Step),Z);
        };
        K.Beam("steel",Rim(292,2280),Rim(292,2770),6);
        K.Beam("dark",Rim(307,2790),Rim(55,2863),6);
        K.Beam("steel",Rim(376,2250),Rim(376,2368),8);
        for (int H:{2310,2368}) K.Beam(H==2368?"brass":"steel",Rim(376,H),Rim(376,H,PI/8),6);
    }
    // Floodlit shield faces the south gate, aligned with the freight road.
    for (int D:{-1,1}) K.B("steel",E+D*139,N-275,2560,15,104,235);
    BayNumber(K,E,N-319,2560);
    K.B("dark",E,N-344,2682,393,85,19);
    K.B("warm",E,N-362,2669,330,21,6);
    K.Light(E,N-430,2650,7400,397);
    K.C("dark",E,N,2883,83,56);
    K.C("warm",E,N,2934,42,52);
    K.C("steel",E,N,2968,67,16);
    K.C("rust",E,N,3143,9,341);
    for (int D:{-1,1}) K.Beam("dark",P(E+D*225,N,2794),P(E,N,3150),4);
    K.B("steel",E,N,3205,176,12,10);
    K.C("warm",E,N,3323,12,23);

    // Utility pipes terminate at the gallery, never across its doors.
    for (int I=0;I<2;++I)
    {
        int X=-1664+I*57;
        K.C(I?"rust":"steel",X,2780,295,15,590);
        for (int Z:{86,352,552}) K.C("zinc",X,2780,Z,21,10);
        K.Beam("dark",P(X,2780,582),P(X+90,2820,662),23);
        K.Beam("steel",P(X+90,2820,662),P(X+90,3088,662),23);
    }
    for (int D:{-1,1})
    {
        K.B("concrete_dark",-620+D*631,2810,40,922,16,85);
        Frame.B("steel",-620+D*204,2789,292,40,59,582);
        K.B("rust",-620+D*204,2755,120,43,9,210);
        K.B("bone",-620+D*204,2747,155,40,6,26);
        K.Beam("steel",P(-620+D*205,2790,257),P(-620+D*205,2690,332),11);
    }
    Frame.B("painted",-620,2736,343,514,189,19,false,FRotator(7,0,0));
    K.B("dark",-620,2644,330,529,18,22);
    K.B("warm",-620,2644,316,183,12,7);
    K.Light(-620,2697,288,3500,379);
    K.B("oxblood",-620,2806,548,2163,18,33);
    // Wrap the projecting command deck in a proper edge girder and sun baffles.
    K.B("dark",2220,3100,1476,1550,41,60);
    for (int J=0;J<10;++J)
    {
        const int X=1516+151*J;
        K.B("steel",X,3095,1476,11,45,65);
        if (X>1850 && X<2240) continue;
        Frame.B("steel",X,3079,1780,9,83,272,false,FRotator(0,16,0));
    }
    Frame.B("painted",2210,3034,1967,1671,127,19);
    K.B("zinc",2210,2968,1962,1683,10,26);
    for (int X:{1530,1830,2250,2890})
        K.Beam("steel",P(X,3110,1870),P(X,2987,1955),11);
    for (int X:{2750,2850,2950})
        K.B("warm",X,3075,1477,63,12,10);
}

static void LodgeExterior(FKit& K,FKit& Frame,int N,int Style)
{
    constexpr int E=3070;
    // The open fan above each gable was visible from the street. Step the
    // weatherboard lengths to meet the sheet roof and cap both rakes.
    for (int D:{-1,1})
    {
        const int X=E+D*451;
        Frame.B("dark",X,N,350,18,1028,26);
        K.B("zinc",X+D*11,N,353,13,1036,12);
        K.B("dark",E+D*427,N,82,10,896,12);
        for (int Y:{-428,-252,252,428})
        {
            K.B("rust",E+D*428,N+Y,205,12,17,287);
            K.Beam("steel",P(E+D*421,N+Y,296),P(X,N+Y,350),8);
        }
        // Downpipes are tight to the foundation, clear of the sill and porch.
        K.C("steel",X,N+385,184,8,340);
        for (int H:{73,286}) K.C("brass",X,N+385,H,11,8);
        K.Beam("steel",P(X,N+385,18),P(X+D*21,N+385,5),12);
        Frame.B(Style==2?"painted":"wood",E+D*446,N,262,74,485,9,false,FRotator(0,0,D*13));
        K.B("zinc",E+D*439,N,119,38,472,8);
        K.B("brass",E+D*484,N,253,5,490,7);
        for (int Y:{-220,220}) K.Beam("steel",P(E+D*419,N+Y,202),P(E+D*474,N+Y,253),5);
        // Framed shutters are folded against the wall, leaving the glass clear.
        for (int Y:{-321,321})
        {
            K.B(Style==0?"olive":"painted",E+D*438,N+Y,178,8,121,125);
            for (int J=0;J<5;++J) K.B("dark",E+D*443,N+Y,131+J*23,4,115,5);
            K.Beam("wood",P(E+D*448,N+Y-58,119),P(E+D*448,N+Y+58,238),7);
        }
        for (int J=0;J<6;++J) K.B("wood",E,N+D*477,386+23*J,764-119*J,13,24);
        for (int S:{-1,1})
        {
            K.Beam("dark",P(E,N+D*512,532),P(E+S*451,N+D*512,359),19,15);
            K.Beam("wood",P(E,N+D*489,393),P(E+S*203,N+D*489,446),13);
        }
        K.B("steel",E,N+D*494,439,59,25,105);
        for (int H:{413,438,463}) K.B("zinc",E,N+D*510,H,53,8,5);
        // Bring the porch eave down onto the existing posts.
        K.Beam("wood",P(E+D*223,N-657,222),P(E+D*223,N-542,311),11);
        K.C("rust",E+D*223,N-660,26,13,45);
        K.C("brass",E+D*223,N-660,116,8,9);
    }
    K.B("zinc",E,N,539,41,1052,14);
    K.B("steel",E,N-675,279,493,13,18);
    K.B("warm",E,N-666,269,87,9,5);
    // Flashed flue, weather hood, and a short run of individual standing seams.
    K.B("dark",E+233,N+233,456,105,110,16,false,FRotator(0,0,21));
    K.C("rust",E+233,N+233,621,35,19);
    for (int D:{-1,1}) K.C("steel",E+233+D*22,N+233,648,3,44);
    K.C("steel",E+233,N+233,673,47,10);
    for (int I=-5;I<=5;++I)
        K.Beam("steel",P(E+17,N+I*89,536),P(E+432,N+I*89,377),4);
    // Vary the three buildings at the shared entrance without touching the doors.
    if (Style==2)
    {
        K.B("oxblood",E+306,N-495,312,110,15,89);
        for (int I:{0,1}) K.B("bone",E+306,N-505,312,I?58:14,7,I?14:58);
    }
    else
    {
        K.B(Style?"olive":"painted",E-304,N-493,305,147,13,58);
        for (int I=0;I<=Style;++I) K.B("bone",E-324+I*33,N-502,305,16,6,40);
    }
}

static void Perimeter(FKit& K,FKit& Frame)
{
    // Attach the wall's service spine to the panel joints. Keep the raised
    // bolsters outside the playable yard and the interior brackets above head height.
    for (int D:{-1,1})
    {
        const int E=3970*D;
        for (int I=0;I<35;++I)
        {
            const int N=-8900+I*400;
            K.B("dark",E-D*44,N,91,16,397,13);
            K.B("rust",E+D*35,N,304,13,390,19);
            if ((I+(D>0?1:0))%4==0)
            {
                Frame.B("concrete_dark",E+D*49,N-196,246,64,76,506);
                Frame.Beam("concrete_dark",P(E+D*127,N-196,5),P(E+D*66,N-196,319),62,69);
                K.B("rust",E+D*64,N-196,389,57,84,66);
                K.B("steel",E,N-196,497,192,109,15);
                K.B("oxblood",E-D*37,N,293,12,324,105);
                K.B("bone",E-D*46,N-106,293,7,23,82);
            }
            if (I%2==0)
            {
                K.B("steel",E,N-196,518,12,17,109);
                K.B("steel",E,N+4,557,9,400,9);
                K.B("steel",E,N+4,509,8,400,6);
                K.B("steel",E,N+204,518,12,17,109);
                K.Beam("steel",P(E,N-196,488),P(E,N-97,555),7);
            }
        }
        // Hooded light stations on the sheltered face of the retaining wall.
        for (int I=0;I<5;++I)
        {
            const int N=-8260+I*2570;
            Frame.B("painted",D*3917,N,457,173,361,22);
            K.B("rust",D*3833,N,451,11,373,42);
            for (int S:{-1,1})
            {
                K.Beam("dark",P(D*3958,N+S*121,318),P(D*3840,N+S*121,452),13);
                K.B("steel",D*3841,N+S*166,508,9,9,117);
            }
            K.B("brass",D*3841,N,565,8,342,8);
            K.Beam("steel",P(D*3920,N,580),P(D*3802,N,710),9);
            K.B("dark",D*3750,N,708,109,63,15);
        }
    }

    // Open trussed lintels above the two sliding gates. All moving and vehicle
    // clearances remain those of the original gate leaves and their stops.
    for (int N:{-9110,4930})
    {
        const int E=N>0?650:0;
        for (int D:{-1,1})
        {
            const int X=E+480*D;
            Frame.B("dark",X,N,656,142,146,101);
            K.B("zinc",X,N,715,166,179,19);
            K.B("rust",X,N,535,179,165,44);
            K.B("steel",X,N,758,61,61,72);
            K.B("warm",X,N,812,31,31,45);
            K.B("steel",X,N,839,48,48,10);
            for (int J:{-1,1}) K.B("steel",X+D*68,N+J*75,309,17,18,626);
            K.Beam("dark",P(X,N,535),P(E+D*322,N,668),32);
            K.B("steel",X+D*356,N,465,557,182,35);
            for (int H:{87,190,374}) K.B("dark",X,N-86,H,151,24,16);
            K.B("warm",X,N-100,383,82,8,6);
        }
        for (int H:{660,784}) Frame.B("steel",E,N,H,863,123,24);
        for (int I=0;I<8;++I)
        {
            int X=E-420+I*105;
            for (int D:{-1,1})
                K.Beam("rust",P(X,N+D*42,I%2?660:784),P(X+105,N+D*42,I%2?784:660),14);
        }
        BayNumber(K,E,N-66,727);
        for (int D:{-1,1})
        {
            K.B("dark",E+263*D,N-74,646,131,45,19);
            K.B("warm",E+263*D,N-77,633,102,31,8);
        }
    }
}

static void CausewayFinish(FKit& K)
{
    // One sub-base ties the concrete pavers into the soil instead of leaving
    // bright sky or dark open slots between them. The original ground owns collision.
    K.B("concrete_dark",0,-4560,-4,672,9120,11);
    for (int I=0;I<30;++I)
    {
        const int N=-8910+300*I;
        K.B("slate",0,N,3.8,11,300,1.3);
        K.B("slate",0,N+150,3.6,566,4,1.3);
        for (int D:{-1,1})
        {
            K.B("gravel",D*365,N,-3,54,298,7.3);
            K.B("steel",D*306,N,3,7,299,3);
            K.B("rust",D*325,N+148,3,33,12,5);
            // Chipped edge paint on the slips where the field crossings meet the lane.
            if (I%7==1 || I%7==5)
                for (int J=0;J<3;++J)
                    K.B("chalk",D*248,N-44+J*44,5.6,17,25,.8,false,FRotator(0,D*17,0));
        }
    }
    K.B("tread",0,-9129,1,580,139,5);
    K.B("concrete_dark",0,-30,1,608,66,5);
    for (int D:{-1,1})
    {
        K.B("steel",D*289,-9129,4,8,134,3);
        for (int N:{-8420,-6550,-4450,-2250,-180})
        {
            int E=D*355;
            K.B("concrete_dark",E,N,13,59,61,29);
            K.C("steel",E,N,32,25,11);
            K.C("brass",E,N,100,16,13);
            K.C("warm",E,N,111,12,9);
            K.C("steel",E,N,119,16,9);
            K.B("steel",E,N,254,21,24,80);
            K.B("painted",E,N-15,255,37,8,63);
            K.B("bone",E,N-21,265,24,4,8);
            K.B("steel",D*266,N,389,82,46,6);
        }
    }
    // Distribution cables connect each gate winch to the wall conduit.
    for (int N:{-9110,4930})
    {
        const int E=N>0?650:0;
        for (int D:{-1,1})
        {
            K.B("steel",E+D*1248,N,494,19,21,76);
            FVector Last=P(E+D*480,N,574);
            for (int I=1;I<=8;++I)
            {
                double T=I/8.;
                FVector Next=P(E+D*(480+768*T),N,574-50*T-163*T*(1-T));
                K.Beam("rubber",Last,Next,5);
                Last=Next;
            }
        }
    }
}

static void Campus(UWorld* W)
{
    FKit K(Assembly(W));
    for (int D:{-1,1})
    {
        for (int I=0;I<35;++I)
        {
            int N=-8900+400*I;
            K.B("concrete",D*3970,N,221,59,399,456,true);
            K.B("concrete_dark",D*3970,N,39,88,400,92);
            K.B("zinc",D*3970,N,453,71,400,10);
            K.B("concrete_dark",D*3970,N-196,241,96,29,495);
        }
        for (int Y:{-9110,4930})
        {
            int Gap=Y>0?650:0;
            int Start=Gap+480*D;
            int Span=FMath::Abs(3980*D-Start);
            for (int I=0;I<9;++I)
            {
                double X=Start+D*(I+.5)*Span/9.;
                K.B("concrete",X,Y,232,Span/9.-1,70,480,true);
                K.B("concrete_dark",X,Y,47,Span/9.,85,104);
                K.B("oxblood",X,Y,235,Span/9.,76,58);
                K.B("concrete_dark",X+D*Span/18.,Y,251,35,108,520);
            }
            K.B("concrete_dark",Start,Y,310,168,153,634,true);
            K.B("oxblood",Start,Y,235,170,158,58);
            K.B("dark",Start,Y-93,496,112,54,25);
            K.B("warm",Start,Y-100,476,93,36,14);
            K.Light(Start,Y-145,434,5600,608);
            K.Light(Start,Y+145,434,5200,603);
            K.B("rust",Start+D*105,Y-130,223,454,29,446,true);
            for (int I=-8;I<=8;++I) K.B("oxblood",Start+D*105+I*26,Y-148,222,14,9,431);
            for (int H:{19,444}) K.B("steel",Start+D*105,Y-130,H,490,64,25);
        }
        Windmill(W,D*3530);
        for (int N=-8530;N<-150;N+=310)
            K.B("tread",D*325,N,2,27,289,2);
    }
    // Only the larger overhangs and braces cast shadows. Small dressing shares
    // the campus batches and does not participate in ray tracing or navigation.
    FKit Frame(Assembly(W),true);
    Perimeter(K,Frame);
    CausewayFinish(K);
    LodgeExterior(K,Frame,-450,1);
    LodgeExterior(K,Frame,-2460,0);
    LodgeExterior(K,Frame,-4540,2);
    FreightDivider(K);
    Hothouse(K,-3420);
    Hothouse(K,-2560);
    Lodge(W,-450,1);
    Lodge(W,-2460,0);
    Lodge(W,-4540,2);
    Salvage(W);
    for (int S:{-1,1})
    {
        K.B("steel",-3030+S*396,-912,626,871,1970,33,false,FRotator(0,0,S*15));
        K.Solar(-3030+S*396,-912,662,693,1760,S*15);
    }
    K.B("painted",-3030,-912,556,1190,1862,115);
    K.B("painted",-3030,-912,654,525,1861,100);
    K.Light(-2770,-1920,296,3300,467);
    for (int N:{-7230,-7790})
    {
        K.C("zinc",-3230,N,257,239,522,true);
        for (int H:{45,366,512}) K.C("steel",-3230,N,H,248,13);
        K.C("dark",-3230,N,540,48,55);
        // Sight tubes and graduated floats face the paddock.
        K.B("dark",-2988,N,218,24,57,280);
        K.B("channel",-2971,N,218,14,34,265);
        K.B("brass",-2962,N,N==-7230?271:169,9,35,17);
        for(int J=0;J<8;++J) K.B("bone",-2963,N+17,106+J*32,7,16,5);
        for(int Z:{77,359}) K.B("steel",-2980,N,Z,51,63,17);
        K.B("rust",-3230,N,577,32,32,62);
    }
    K.B("rust",-3230,-7510,601,32,590,31);
    for(int Y:{-7350,-7670}) K.B("steel",-3230,Y,601,49,23,49);
    // Paddock, solid rails and faceted cattle.
    for (int D:{-1,1})
    {
        K.B("wood",-1570+D*694,-7650,58,12,1350,118,true);
        K.B("wood",-1570,-7650+D*670,58,1390,12,118,true);
        for (int J=-3;J<=3;++J)
        {
            K.B("rust",-1570+D*694,-7650+J*221,76,18,18,152);
            K.B("rust",-1570+J*230,-7650+D*670,76,18,18,152);
        }
    }
    for (int I=0;I<3;++I)
    {
        auto* Cow=Assembly(W,P(-1910+I*335,-7570+(I%2? -381:176),0));
        Cow->SetActorRotation(FRotator(0,37+I*98,0));
        FKit A(Cow);
        A.B("bone",0,0,111,82,174,85,true);
        A.B(I==1?"dark":"rust",0,28,114,85,76,84);
        for (int S:{-1,1}) for (int T:{-1,1})
        {
            A.B("bone",S*27,T*65,38,21,20,73);
            A.B("dark",S*27,T*65,8,23,23,17);
        }
        A.B("rust",0,101,121,61,68,62,false,FRotator(-19,0,0));
        A.B("canvas",0,132,104,53,25,31);
        for (int D:{-1,1})
        {
            A.B("dark",D*30,114,131,6,7,7);
            A.B("rust",D*38,93,143,25,14,12);
        }
        A.Beam("dark",P(0,-86,141),P(4,-105,49),7);
    }
    // Flush segmented concrete spine and hooded work lights.
    for (int I=0;I<30;++I)
    {
        int Y=-8910+I*300;
        K.B("concrete_dark",0,Y,0,611,299,6);
        for (int D:{-1,1})
        {
            K.B("concrete",D*144,Y,3,278,297,4);
            K.B("brass",D*269,Y,6,6,212,1);
        }
    }
    for (int N:{-8420,-6550,-4450,-2250,-180}) for (int D:{-1,1})
    {
        const int E=355*D;
        K.C("steel",E,N,194,7,388);
        K.C("rust",E,N,47,16,94);
        K.B("steel",D*311,N,381,104,10,12);
        K.Beam("steel",P(E,N,303),P(D*282,N,377),7);
        K.B("dark",D*265,N,373,56,35,12);
        K.B("warm",D*265,N,364,48,27,7);
        K.Light(D*249,N,331,25500,821);
    }
    // Gate hardware, supply racks and an open sided collection point.
    for (int D:{-1,1})
    {
        K.B("tread",0,-9210+D*19,2,1610,10,6);
        K.B("steel",D*394,-9200,190,16,26,380);
        for (int H:{45,390}) K.B("steel",D*594,-9290,H,469,17,16);
        K.B("steel",D*448,-9270,166,12,21,102);
        K.B("rust",D*417,-9270,166,78,15,7);
        for (int I=0;I<5;++I)
        {
            K.B("steel",D*3920,-8260+I*2570,556,14,14,331);
            K.B("steel",D*3830,-8260+I*2570,712,187,13,13);
            K.B("warm",D*3750,-8260+I*2570,695,77,44,10);
            K.Light(D*3700,-8260+I*2570,622,12500,1027);
        }
    }
    for (int N:{-6990,-7140,-7320}) K.Crate(-2760,N,0);
    for (int I=0;I<4;++I) K.Crate(1380+I*124,-7710,0);
    K.Solar(2840,-7660,410,518,698,0);
    for (int Y:{-7940,-7390}) for (int X:{2630,3060}) K.B("dark",X,Y,367,12,12,89);
    // West-side runnel, nursery lamps and harvest crates.
    for (int N:{-1150,-3350,-5550})
    {
        K.B("channel",-1944,N,5,76,1660,8);
        K.B("glass",-1944,N,13,74,1660,4);
        K.B("concrete",-1988,N,9,13,1670,22);
        for (int Y:{-681,0,681}) K.B("tread",-1944,N+Y,17,126,91,6);
    }
    for (int E:{-2560,-3420})
    {
        K.B("steel",E,-5911,287,295,37,16);
        K.B("warm",E,-5930,275,166,17,8);
        K.Light(E,-6011,240,4600,532);
        K.C("rust",E-166,-5912,75,7,146);
        K.C("brass",E-166,-5912,147,19,6);
    }
    K.B("canvas",0,4630,310,588,369,17,false,FRotator(9,0,0));
    for (int X:{-270,270}) K.C("steel",X,4760,162,8,334,true);
    for (int X:{-175,-60,55}) K.Crate(X,4670,0);
}

static void Archive(UWorld* W)
{
    // Gallery roof is the archive floor. Its north door opens onto a separate flight.
    FRoom A(W,-392,3680,604);
    A.Portal(0,600,765,340,"bone");
    A.B("bone",0,0,330,1530,1220,20,true);
    A.B("bone",0,-600,51,1530,24,102,true);
    A.B("bone",0,-600,303,1530,24,74,true);
    A.Sash(P(0,-600,184),P(1480,0,0),P(0,0,164),8,2,true,"face_zinc",9,28);
    // Lintel and stepped drip cap above the archive glazing. The north
    // escape stair is on the opposite side of this room.
    A.B("dark",0,-621,93,1520,42,14);
    A.B("zinc",0,-642,286,1567,102,14);
    A.B("rust",0,-694,286,1578,11,21);
    for(int I=-4;I<=4;++I)
        A.Beam("steel",P(I*184,-614,334),P(I*184,-685,286),8);
    for(int D:{-1,1}) A.B("oxblood",D*750,-620,182,26,29,245);
    for(int D:{-1,1})
    {
        A.B("bone",D*753,0,160,24,1200,320,true);
        A.Rack(D*440,530,506,5);
        A.Desk(D*366,-338,370);
        A.Lamp(D*328,-30,298,20000);
        for(int I=-2;I<=2;++I)
        {
            A.B("wood",D*734,I*186,171,11,162,132);
            A.B("paper",D*726,I*186,171,6,144,116);
            for(int J=-2;J<=2;++J)
                A.B("slate",D*720,I*186,171+J*16,5,79+J*9,5);
        }
    }
    A.B("tread",0,816,-12,262,470,24,true);
    A.B("steel",0,1047,52,265,10,105,true);
    A.B("steel",127,823,52,10,452,105,true);
    A.B("steel",-127,709,52,10,190,105,true);
    A.B("steel",-545,927,-315,1024,196,22,true,FRotator(0,0,-36.1));
    for(int I=0;I<36;++I)
        A.B("tread",-959+I*23,927,-604+I*16.78,25,199,10);
    for(int D:{-1,1})
    {
        A.B("brass",-545,927+D*98,-213,1024,9,10,true,FRotator(0,0,-36.1));
        for(int I=0;I<=6;++I)
            A.B("steel",-959+I*138,927+D*98,-555+I*100.6,7,7,98,true);
    }
}

static void SiloFittings(FKit& K,int E)
{
    // Ladder and half hoops follow the southwest tangent of the shell.
    // Start above the base ring, out of the service door and freight court.
    auto At=[E](double Side,double Out,double Z)
    {
        return P(E+.8*Side-.6*Out,3660-.6*Side-.8*Out,Z);
    };
    for(int D:{-1,1})
    {
        K.Beam("steel",At(30*D,414,288),At(30*D,414,2170),7);
        for(int Z=318;Z<=2000;Z+=239)
            K.Beam("rust",At(30*D,377,Z),At(30*D,418,Z),9);
    }
    for(int Z=297;Z<2070;Z+=38)
        K.Beam("zinc",At(-30,414,Z),At(30,414,Z),5);
    for(int Z=582;Z<=2070;Z+=181)
    {
        for(int I=0;I<4;++I)
        {
            const double A=I*PI/4,B=(I+1)*PI/4;
            K.Beam("rust",At(46*FMath::Cos(A),414+58*FMath::Sin(A),Z),
                   At(46*FMath::Cos(B),414+58*FMath::Sin(B),Z),6);
        }
        K.Beam("rust",At(-46,414,Z),At(46,414,Z),6);
    }
    K.Beam("steel",At(0,472,582),At(0,472,2030),5);
    K.C("zinc",E,3660,2034,389,71);
    // Roof handrail with a break where the ladder rises over the lip.
    auto Rim=[E](int I,int H)
    {
        const double A=I*PI/12.;
        return P(E+377*FMath::Cos(A),3660+377*FMath::Sin(A),H);
    };
    for(int I=0;I<24;++I)
    {
        K.Beam("steel",Rim(I,2069),Rim(I,2174),7);
        if(I!=15) K.Beam("steel",Rim(I,2174),Rim(I+1,2174),8);
    }
    for(int Z:{442,934,1427,1886})
    {
        K.C("steel",E+180,3304,Z,25,21);
        K.B("rust",E+180,3330,Z,28,67,13);
    }
    for(int Z:{357,1626}) K.B("dark",E,3268,Z,166,23,111);
    // Single and double bars are repeated on the corresponding service hatches.
    for(int Z:{357,1626})
    {
        const int Count=E<-3000?1:2;
        for(int I=0;I<Count;++I)
            K.B("bone",E+49*I-24*(Count-1),3250,Z,21,16,91,false,FRotator(0,0,-13));
    }
    K.B("steel",E,3246,426,246,114,13);
    for(int D:{-1,1})
        K.Beam("rust",P(E+D*105,3289,365),P(E+D*105,3204,424),11);
}

static void MillTower(FKit& K)
{
    // Formerly a solid block with luminous panels. Keep the same outside
    // dimensions, but put the risers and floor plates behind real openings.
    for(int E:{392,1430}) K.B("painted",E,4010,1070,34,1510,2150,true);
    K.B("painted",911,4748,1070,1004,34,2150,true);
    K.B("face_steel",911,4010,2131,1072,1510,28,true);
    for(int H:{8,388,901,1426,2010})
        K.B("face_concrete",911,4010,H,1004,1442,26,true);
    for(int E:{844,949,1215})
    {
        K.C("rust",E,3832,1063,38,2122);
        for(int H:{342,775,1208,1641,2074}) K.C("face_zinc",E,3832,H,45,19);
    }
    auto Wall=[&](int L,int R,double Bottom,double Top)
    {
        K.B("painted",(L+R)*.5,3272,(Bottom+Top)*.5,R-L,34,Top-Bottom,true);
    };
    Wall(409,525,-5,2145);
    Wall(525,785,-5,1077.5);
    Wall(525,785,1962.5,2145);
    Wall(785,995,-5,2145);
    Wall(1385,1413,-5,2145);
    K.Window(655,3255,1520,260,885,4,9);
    // A shallow projecting bay on the right has a separate return at each
    // floor. The oxide-red cladding terminates at every sill and head.
    int Previous=-5;
    for(int H:{388,901,1426,2010})
    {
        const int Sill=H-193,Head=H-81;
        Wall(995,1385,Previous,Sill);
        Previous=Head;
        K.Window(1190,3205,H-137,390,112,6,2);
        for(int X:{988,1392}) K.B("face_steel",X,3233,H-137,16,74,129);
        for(int Z:{Sill-7,Head+7}) K.B("face_zinc",1190,3233,Z,398,65,14);
        K.B("face_steel",966,3222,H,1050,57,19);
        for(int X:{514,794,944,1399})
            K.Beam("rust",P(X,3256,H-56),P(X,3198,H),10);
    }
    Wall(995,1385,Previous,2145);
    for(int X:{884,1414}) K.B("oxblood",X,3240,1530,X==884?148:32,45,1120);
    for(int H:{1034,1385,1598,1778,2019}) K.B("oxblood",1178,3240,H,440,45,67);
    for(int X:{455,811,966,1404})
    {
        K.B("face_steel",X,3245,1068,21,35,2135);
        for(int I=1;I<=12;++I) K.B("face_zinc",X,3226,I*164,39,9,23);
    }
}

static void Mill(UWorld* W)
{
    // Preserve the freight court and the side exit to Brooklyn behind the mill.
    FKit K(Assembly(W));
    for (int E:{-3210,-2370})
    {
        K.C("concrete_dark",E,3660,65,409,148,true);
        K.C("bone",E,3660,1055,390,1890,true);
        K.C("oxblood",E,3660,1625,393,169);
        for (int Z:{183,736,1230,1980,2070}) K.C("steel",E,3660,Z,397,10);
        for (int I=0;I<24;++I)
        {
            double U=E+392*FMath::Cos(I*PI/12),V=3660+392*FMath::Sin(I*PI/12);
            K.C("zinc",U,V,1024,3,2050);
        }
        for (int S:{-1,1})
        {
            K.C("steel",E+S*132,3660,2100,62,211);
            K.C("zinc",E+S*132,3660,2200,78,20);
        }
        K.C("rust",E+180,3304,1050,18,2070);
        K.Door(E,3266,0);
        SiloFittings(K,E);
    }
    for (int Z:{1690,1840}) K.B("steel",-700,3600,Z,2780,158,20);
    for (int I=0;I<18;++I) for (int V:{3529,3671})
        K.Beam("rust",P(-2050+I*150,V,I%2?1690:1840),P(-1900+I*150,V,I%2?1840:1690),15);
    for (int D:{-115,115}) K.B("dark",-895+D,3600,1210,28,86,1440);
    K.C("rust",-895,3600,2050,184,374);
    for (int H:{1890,2140,2230}) K.C("zinc",-895,3600,H,192,15);
    K.C("dark",-895,3600,2260,208,45);
    // Exposed conveyor return and guard rails from the grain bins to the
    // separator, stopping either side of the round hopper and service tower.
    K.B("dark",-700,3600,1756,2780,76,61);
    for(int S:{-1,1})
    {
        const int Y=3600+S*67;
        K.B("zinc",-1519,Y,1936,794,8,9);
        K.B("zinc",-137,Y,1936,986,8,9);
        for(int I=0;I<=12;++I)
        {
            int X=-1910+I*187;
            if(X<-1120 || X>-630) K.B("steel",X,Y,1891,8,8,89);
        }
    }
    for(int D:{-1,1})
    {
        K.Beam("rust",P(-895+D*115,3598,1550),P(-895+D*324,3598,1687),21);
        K.B("zinc",-895+D*112,3444,2010,14,51,211);
    }
    // Terraced loading hall and stair tower.
    // A sorting trolley parked beside the existing M04 receiving lane.
    FRoom Cart(W,-1460,695,0);
    for(int D:{-1,1}) for(int J:{-1,1})
        Cart.C("dark",D*40,J*57,11,10,22);
    Cart.B("brass",0,0,24,111,159,9,true);
    for(int D:{-1,1}) Cart.B("steel",D*43,-73,61,5,6,76);
    Cart.B("dark",0,-73,97,94,8,9);
    Cart.B("wood",0,24,53,96,88,51,true);
    for(int S:{-1,1}) Cart.B("steel",S*31,24,54,8,90,53);
    Cart.B("slate",-6,19,96,62,31,34);
    for(int J=0;J<6;++J) Cart.B("dark",-19,3,85+4*J,26,3,2);
    Cart.B("warm",7,3,101,17,3,6);
    Cart.Beam("zinc",P(15,17,112),P(34,17,157),2);
    for(int J=-1;J<=1;++J)
    {
        Cart.C("oxblood",J*29,-46,54,12,52);
        Cart.C("brass",J*29,-46,82,5,6);
    }
    Museum(W);
    Command(W);
    Utilities(W);
    Archive(W);
    MillTower(K);
    K.B("steel",2260,3910,1020,790,820,912,true);
    K.Rail(-626,2822,613,2100);
    K.Rail(2300,2950,588,2000);
    for (int E:{800,1220,1530})
    {
        K.C("dark",E,3900,2290,61,353);
        K.C("zinc",E,3900,2460,76,31);
    }
    // Staggered growing terraces on both roofs.
    for (int I=0;I<4;++I)
    {
        int X=I<2?-400:2330,Y=I<2?3210+I*280:3090+(I-2)*294,Z=I<2?955:596;
        K.B("wood",X,Y,Z,1400,204,62);
        for (int J=-8;J<=8;++J) for (int D:{-1,1})
            K.B(J%3?"leaf":"olive",X+J*79,Y+D*44,Z+61,65,65,66,false,FRotator(J*7,29,27));
    }
    for (int Y:{3190,3610,4030})
        K.Beam("dark",P(2550,Y,1190),P(2930,Y,1520),49);
    // Real stair treads with a smooth sloped collision surface.
    for (int Flight=0;Flight<3;++Flight)
    {
        int E=Flight*635+20,H=Flight*510;
        for (int J=0;J<30;++J)
            K.B("tread",E+J*21,2700,H+J*17,24,190,13);
        K.B("steel",E+315,2700,H+242,817,182,23,true,FRotator(0,0,-38.77));
        for (int D:{-92,92})
        {
            K.B("brass",E+317,2700+D,H+351,814,8,8,true,FRotator(0,0,-38.77));
            for (int I=0;I<=5;++I) K.B("brass",E+127*I,2700+D,H+49+I*102,7,7,98);
        }
    }
    K.B("steel",2069,2890,1522,302,573,23,true);
    for(int D:{-1,1}) K.B("brass",2040+D*173,2960,1581,10,310,96,true);
    K.Rail(2060,2610,1534,300);
    // Recessed window bays, utility risers and maintenance landings.
    for (int E:{430,903,1320,1410}) K.C("zinc",E,3200,1110,13,2010);
    for (int I=0;I<8;++I) K.B("brass",517+I*139,3210,2072,6,6,98);
    K.Rail(1090,3230,2150,1300);
    K.Rail(2190,3060,2020,1500);
    for (int E:{-1770,-1600})
    {
        K.C("rust",E,3120,666,38,1320);
        K.B("steel",E+690,3120,1300,1400,72,72);
        for (int Z=160;Z<1290;Z+=259) K.C("zinc",E,3120,Z,45,19);
    }
    for (int I=0;I<9;++I)
    {
        K.B("warm",166+I*194,2596,188+I*156,24,16,8);
        if (I%2==0) K.Light(166+I*194,2520,207+I*156,5800,440);
    }
    K.Light(2020,2910,1760,5100,525);
    FKit Frame(Assembly(W),true);
    HeaderTank(K,Frame);
}

// Dressing only. The continuous FarmGround underneath owns all traces and navigation.
static void Groundwork(UWorld* World)
{
    FKit K(Assembly(World));
    FRandomStream R(71235);
    auto Rand=[&](float A,float B){ return R.FRandRange(A,B); };
    auto Patch=[&](const char* M,double E,double N,double Z,double W,double L,double H,double Yaw)
    {
        K.B(M,E,N,Z,W,L,H,false,FRotator(0,Yaw,0));
    };
    auto Verge=[&](double E,double N,double Z)
    {
        for (int J=0;J<6;++J)
        {
            const double Size=Rand(3,13);
            Patch(J%2?"slate":"silt",E+Rand(-36,36),N+Rand(-31,31),Z,Size,Size*1.46,Size*.56,Rand(0,180));
        }
        for (int J=0;J<9;++J)
        {
            const FVector Foot=P(E+Rand(-9,9),N+Rand(-9,9),Z-1);
            K.Beam(J%3?"straw":"olive",Foot,Foot+P(Rand(-17,17),Rand(-17,17),Rand(9,35)),Rand(1,3),1.2);
        }
    };
    // Short UV spans on the yard floor avoid stretching the dirt across the block.
    // Preserve a single walkable collision surface and keep the finish below the road.
    for (int X=0;X<8;++X) for (int Y=0;Y<14;++Y)
        Patch("alluvium",-3692.5+1055*X,-8890+1060*Y,-1.5,1055,1060,2.4,180*R.RandRange(0,1));
    for (int N:{-450,-2460,-4540})
    {
        for (int I=0;I<10;++I)
        {
            Verge(2540+I*122,N-1040+Rand(-36,36),.6);
            Verge(2550+I*126,N+542+Rand(-29,29),.6);
        }
        // Weathered timber edging and short sleeper returns at the thresholds.
        for (int D:{-1,1})
        {
            K.B("wood",3140,N-723+D*262,3,904,13,9);
            for (int J=0;J<5;++J)
                K.B("rust",2730+J*201,N-723+D*268,6,14,17,16);
        }
    }
    for (int I=0;I<16;++I)
    {
        const double E=Rand(2640,3610), N=Rand(-6690,-5740);
        Verge(E,N,1);
    }
    for (int I=0;I<14;++I)
    {
        K.B("silt",1980,-245-I*467,1,20,460,6);
        for (int J=0;J<3;++J) Verge(2003,-65-I*467-J*157,1);
    }
    for (int D:{-1,1}) for (int J=0;J<7;++J)
        K.B("gravel",D*(453+J*224),-145,0,223,285,2);

    // A recessed drainage strip with steel bars across the mouth.
    auto Drain=[&](int E,int N,int L,double Z)
    {
        K.B("rubber",E,N,Z,29,L,1);
        for (int D:{-1,1}) K.B("steel",E+D*15,N,Z+1,3,L,2);
        for (int I=6;I<L;I+=10) K.B("tread",E,N-L/2+I,Z+1,28,4,2);
    };
    // Junction at the end of the concrete spine. Keep the top below the pawn's soles.
    K.B("slate",0,1350,-2,4360,2700,5);
    for (int I=-8;I<8;++I) for (int J=0;J<10;++J)
    {
        int E=I*270+135,N=J*270+135;
        const int Shade=R.RandRange(0,12);
        Patch(Shade==0?"slate":Shade<4?"silt":"concrete",E,N,-1,268,268,6,R.RandRange(0,3)*90);
        if (Shade==4 || Shade==6)
        {
            FVector A=P(E-135,N+Rand(-70,70),2.35);
            for (int T=0;T<5;++T)
            {
                FVector B=A+P(Rand(14,42),Rand(-21,21),0);
                K.Beam("slate",A,B,1.6,.47);
                if (T==2) K.Beam("slate",B,B+P(21,32,0),1,.4);
                A=B;
            }
        }
    }
    for (int D:{-1,1})
    {
        Drain(D*532,1340,2610,2.7);
        for (int I=0;I<13;++I) K.B("silt",D*495,100+I*200,3,33,198,3);
        for (int I=0;I<5;++I)
            K.B("chalk",D*274,54+I*88,3,7,60,1);
    }
    // Pump at E -160 / N 900. Interrupted masonry ring, inset brass band and spill.
    K.C("concrete_dark",-160,900,2,292,3);
    K.C("silt",-160,900,3,250,3);
    K.C("brass",-160,900,4,207,2);
    K.C("slate",-160,900,4,202,3);
    K.C("wetstone",-160,900,5,112,2);
    for (int I=0;I<32;++I)
    {
        double A=I*PI/16.;
        Patch(I%4?"concrete":"silt",-160+267*FMath::Sin(A),900+267*FMath::Cos(A),4,49,46,5,I*11.25);
        if (I%4==0) K.C("brass",-160+266*FMath::Sin(A),900+266*FMath::Cos(A),7,5,1.5);
    }
    for (int I=0;I<15;++I)
        K.C("wetstone",-146+Rand(-29,35),826-I*6,5.8+I*.04,Rand(8,29),.9);
    // Freight lane and worn diagonal bay markings.
    for (int I=0;I<6;++I) for (int J=0;J<9;++J)
        Patch((I+J)%4?"concrete_dark":"slate",-2300-I*280,145+J*290,0,278,288,4,R.RandRange(0,1)*180);
    for (int I=0;I<3;++I)
    {
        int E=-1020-I*695;
        K.B("chalk",E,265,3,564,9,1);
        for (int D:{-1,1}) K.B("chalk",E+D*279,381,3,9,224,1);
        for (int J=0;J<10;++J) Patch("chalk",E-225+J*49,302,3,19,58,1,32);
    }
    for (int D:{-1,1}) for (int I=0;I<54;++I)
    {
        const double N=-180+I*20;
        Patch("slate",-2850+D*87+FMath::Max(0.,450-N)*.18,N,2.8,22,Rand(3,10),.8,D*13);
    }
    // Residential threshold and dry garden paths.
    for (int N:{-450,-2460,-4540})
    {
        K.B("concrete_dark",3070,N,-5,890,968,14);
        K.B("gravel",2980,N-723,0,1170,526,3);
        for (int J=0;J<3;++J)
        {
            K.B("wood",3070,N-511-49*J,3,332,47,9);
            for (int D:{-1,1}) K.C("steel",3070+D*143,N-511-49*J,8,3,1);
        }
        for (int J=0;J<6;++J)
            Patch(J%2?"silt":"concrete",3060-J*159,N-786+Rand(-14,14),1,137,112,7,Rand(-5,5));
        for (int D:{-1,1}) for (int J=0;J<6;++J)
            Verge(3070+D*482,N-625+J*196,1);
    }
    for (int J=0;J<13;++J)
        K.B("gravel",2245,-260-J*505,0,492,505,2);
    for (int J=0;J<12;++J)
        Patch("wood",1200+J*65,882,3,62,237,5,0);
    for (int J=0;J<6;++J) Verge(1120+J*152,734,3);
    // Repeated foot traffic at the ends of every field.
    for (int N:{-1150,-3350,-5550}) for (int D:{-1,1})
    {
        for (int J=0;J<3;++J)
            K.B("gravel",D*(642+J*507),N-1090,0,506,430,3);
        for (int J=0;J<9;++J)
        {
            Verge(D*(620+J*146),N-892+Rand(-19,19),2);
            if (D==1) Verge(1938+Rand(-24,24),N-740+J*185,1);
            else Verge(-2120+Rand(-14,14),N-740+J*185,1);
        }
    }
    for (int D:{-1,1}) for (int J=0;J<57;++J)
        Verge(D*Rand(3800,3890),-8900+J*239,0);
    for (int E:{-2560,-3420})
        for (int J=0;J<4;++J) K.B("concrete_dark",E,-5960-J*119,0,315,116,6);
    for (int J=0;J<7;++J)
        K.B("gravel",-1580,-7070-J*195,0,1350,194,2);
    for (int J=0;J<17;++J) Verge(-2235+J*80,-8330,1);
    for (int J=0;J<12;++J) Verge(2230+J*102,-8170,1);
}

bool Install(UWorld* World)
{
    if (FParse::Param(FCommandLine::Get(),TEXT("ClassicFarm"))) return false;
    // Only replace terrain pieces embedded in the original Brooklyn block.
    // Retain the hand pump, trade station, living quarter, depot and all six actors.
    AStaticMeshActor* Ground=nullptr;
    for (TActorIterator<AStaticMeshActor> It(World);It;++It)
        if (It->ActorHasTag("FarmGround")) { Ground=*It; break; }
    if (!Ground) return false;
    const double AssemblyStart=FPlatformTime::Seconds();
    for (TActorIterator<AStaticMeshActor> It(World);It;++It)
    {
        UStaticMesh* Surface=It->GetStaticMeshComponent()->GetStaticMesh();
        if (!Surface) continue;
        const auto Name=Surface->GetFName();
        // The farm and Greyline_SouthSalt in the old basin share SM_Basin.
        // Only retire scenery anchored in this block, never the distant floor.
        if ((Name=="SM_NY_Farm" || Name=="SM_Basin" || Name=="SM_Windbreak") &&
            FVector::DistSquared2D(It->GetActorLocation(),Ground->GetActorLocation())<FMath::Square(10000.))
        {
            It->SetActorHiddenInGame(true);
            It->SetActorEnableCollision(false);
        }
    }
    auto* Floor=Ground->GetStaticMeshComponent();
    Floor->SetCastShadow(false);
    Floor->SetMobility(EComponentMobility::Movable);
    Floor->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
    Floor->SetMaterial(0,Finish(TEXT("alluvium")));
    Floor->SetWorldTransform(FTransform(FQuat::Identity,P(0,-2000,-51),P(84.4,148.4,1)));
    Floor->SetCollisionProfileName(TEXT("BlockAll"));
    Floor->SetCanEverAffectNavigation(true);
    for (TActorIterator<ANavMeshBoundsVolume> It(World);It;++It)
    {
        It->GetRootComponent()->SetMobility(EComponentMobility::Movable);
        FVector O,H;
        It->GetActorBounds(false,O,H);
        It->SetActorScale3D(It->GetActorScale3D()*FVector(7300/FMath::Max(1.,H.X),4110/FMath::Max(1.,H.Y),1));
        It->SetActorLocation(P(0,-2000,0));
        if (auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(World)) Nav->OnNavigationBoundsUpdated(*It);
        break;
    }
    Fields(World);
    Groundwork(World);
    Campus(World);
    Mill(World);
    UE_LOG(LogAshFarm, Log, TEXT("Farmstead assembly %.2f ms"), (FPlatformTime::Seconds()-AssemblyStart)*1000.);
    return true;
}
}
