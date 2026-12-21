#pragma once

#include "FieldPanels.h"
#include <initializer_list>

namespace AshMotorArt
{
    // The Caldera plate scans use object UVs. Dirt, normals and specular
    // breakup must travel with the wheel or airframe when the vehicle turns.
    enum ETrim { Zinc=Total, Brass, Oxblood, Jade, Olive, Waxed, Glazing, Ivory, Red, White, Hide };
    inline UMaterialInterface* CoachFinish(int Index)
    {
        static const TCHAR* Names[]={
            TEXT("MI_Relic_steel"),TEXT("MI_Relic_painted"),TEXT("MI_Relic_dark"),TEXT("M_rubber"),
            TEXT("M_blue"),TEXT("MI_Relic_orange"),TEXT("M_old_paint"),TEXT("M_circuit_amber"),
            TEXT("M_circuit_cyan"),TEXT("MI_Relic_zinc"),TEXT("MI_Relic_brass"),TEXT("MI_Relic_oxblood"),
            TEXT("MI_Relic_jade"),TEXT("M_olive"),TEXT("M_canvas"),TEXT("M_glass"),TEXT("M_enamel"),
            TEXT("M_sunset"),TEXT("M_frost"),TEXT("M_grease")};
        static_assert(UE_ARRAY_COUNT(Names)==Hide+1);
        const TCHAR* Name=Names[Index];
        const FString Path=FString::Printf(TEXT("/Game/0_/Warehouse/Greyline/%s/%s.%s"),
            Name[1]=='I'?TEXT("Caldera"):TEXT("Materials"),Name,Name);
        if (auto* Material=LoadObject<UMaterialInterface>(nullptr,*Path)) return Material;
        return Finish(Index<Total?Index:Iron);
    }

    struct FCoach : FSheet
    {
        UStaticMesh* Build() { return Bake(CoachFinish); }

        struct FStation
        {
            V P;
            double W,H;
        };

        // Join transverse stations with a smooth, seam-split tangent frame.
        // Width is measured along U, height along T. Closed sections revolve
        // back through the bore (rubber sidewalls, hollow intake lips, rims).
        void Loft(int Paint,std::initializer_list<FStation> Sections,V U=V::RightVector,V T=V::UpVector,
            int Segments=16,double Shape=1.,bool Closed=false)
        {
            const int Count=int(Sections.size());
            const FStation* R=Sections.begin();
            const int Rows=Count+int(Closed), Stride=Segments+1;
            const V Axis=V::CrossProduct(U,T);
            const double Sign=V::DotProduct(Axis,R[1].P-R[0].P)<0.?-1.:1.;
            TArray<V> Grid;
            Grid.Reserve(Count*Segments);
            auto Curve=[Shape](double C)
            {
                return FMath::Abs(C)<1.e-7?0.:FMath::Sign(C)*FMath::Pow(FMath::Abs(C),Shape);
            };
            for (const FStation& Slice:Sections)
                for (int I=0;I<Segments;++I)
                {
                    const double A=2.*UE_DOUBLE_PI*I/Segments;
                    Grid.Add(Slice.P+U*(Slice.W*Curve(FMath::Cos(A)))+T*(Slice.H*Curve(FMath::Sin(A))));
                }
            auto At=[&](int J,int I)->const V&
            {
                const int Row=Closed?(J+Count)%Count:FMath::Clamp(J,0,Count-1);
                return Grid[Row*Segments+(I+Segments)%Segments];
            };
            TArray<FVertexInstanceID> Points;
            Points.Reserve(Rows*Stride);
            // The broadest station fixes texel density. A slender nose or
            // small end cap must not stretch a single chip over the hull.
            int Reference=0;
            for (int J=1;J<Count;++J)
                if (R[J].W+R[J].H>R[Reference].W+R[Reference].H) Reference=J;
            double Along=0.;
            for (int J=0;J<Rows;++J)
            {
                if (J) Along+=V::Distance(At(J,0),At(J-1,0));
                double Arc=0.;
                for (int I=0;I<Stride;++I)
                {
                    if (I) Arc+=V::Distance(At(Reference,I),At(Reference,I-1));
                    const V P=At(J,I);
                    const V Across=(At(J,I+1)-At(J,I-1)).GetSafeNormal();
                    const V Forward=(P-At(J-1,I)).GetSafeNormal()+(At(J+1,I)-P).GetSafeNormal();
                    const V Normal=V::CrossProduct(Across,Forward).GetSafeNormal()*Sign;
                    const FVertexID Vertex=Mesh.CreateVertex();
                    Mesh.GetVertexPositions()[Vertex]=FVector3f(P);
                    const FVertexInstanceID Id=Mesh.CreateVertexInstance(Vertex);
                    Channels.GetVertexInstanceNormals()[Id]=FVector3f(Normal);
                    Channels.GetVertexInstanceTangents()[Id]=FVector3f(Across);
                    Channels.GetVertexInstanceBinormalSigns()[Id]=float(Sign);
                    Channels.GetVertexInstanceUVs().Set(Id,0,FVector2f(Arc/120.,Along/120.));
                    Points.Add(Id);
                }
            }
            if (!Slots.Contains(Paint)) Slots.Add(Paint,Mesh.CreatePolygonGroup());
            const FPolygonGroupID Group=Slots.FindChecked(Paint);
            auto Face=[&](int A,int B,int C)
            {
                if (Sign<0.) Swap(B,C);
                FVertexInstanceID Ids[]={Points[A],Points[B],Points[C]};
                Mesh.CreateTriangle(Group,MakeArrayView(Ids));
            };
            for (int J=1;J<Rows;++J)
                for (int I=0;I<Segments;++I)
                {
                    const int K=(J-1)*Stride+I;
                    Face(K,K+Stride,K+1);
                    Face(K+1,K+Stride,K+Stride+1);
                }
            if (!Closed)
                for (int J:{0,Count-1})
                    for (int I=0;I<Segments;++I)
                        Tri(Paint,R[J].P,At(J,I),At(J,I+1),R[J?J-1:1].P);
        }

        void Draped(int Paint,V A,V B,double Radius,double EndRadius,int Segments=10)
        {
            V U,T;
            const V Length=B-A;
            Length.GetSafeNormal().FindBestAxisVectors(U,T);
            Loft(Paint,{{A,.51*Radius,.51*Radius},{A+Length*.12,Radius,Radius},
                {A+Length*.36,1.04*Radius,1.04*Radius},{A+Length*.77,EndRadius,EndRadius},
                {A+Length*.92,EndRadius*1.04,EndRadius},{B,.65*EndRadius,.65*EndRadius}},U,T,Segments);
        }

        // Profile coordinates are (axial distance, radial distance), outside
        // wall first. The first pair of points must span an axial distance.
        void Rim(int Paint,V P,V Axis,double R,double Bore,double Width,int N=24)
        {
            V U,T;
            Axis.FindBestAxisVectors(U,T);
            const V H=Axis*(Width*.5);
            const double Lip=FMath::Min(Width*.24,(R-Bore)*.35);
            Loft(Paint,{{P-H,R-Lip,R-Lip},{P-H+Axis*Lip,R,R},{P+H-Axis*Lip,R,R},
                {P+H,R-Lip,R-Lip},{P+H,Bore,Bore},{P-H,Bore,Bore}},U,T,N,1.,true);
        }

        void LampUnit(V P,double Radius,int Light)
        {
            const V Axis=V::ForwardVector*Radius;
            Rod(Charcoal,P-Axis,P,Radius*1.22,16);
            Rim(Zinc,P,V::ForwardVector,Radius*1.14,Radius*.87,Radius*.38,16);
            Rod(Light,P-Axis*.06,P+Axis*.09,Radius*.85,16);
            Rod(Glazing,P+Axis*.1,P+Axis*.18,Radius*.9,16,.78);
        }
    };
}
