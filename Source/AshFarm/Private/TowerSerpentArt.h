#pragma once

#include "MotorCoachwork.h"
#include "SiegeArt.h"

// Spire Viper. Local centimetres, +X along the snout. The landmark is
// one of the baked NY blocks. Nothing here edits the block or its collision.
namespace SerpentArt
{
    using V=FVector;
    using Piece=TObjectPtr<UStaticMeshComponent>;
    constexpr double Tau=2.*UE_DOUBLE_PI;
    constexpr int Obsidian=AshMotorArt::Charcoal, Scale=AshMotorArt::Jade, Belly=AshMotorArt::Brass,
                  Tooth=AshMotorArt::Bone, Gum=AshMotorArt::Oxblood, Horn=AshMotorArt::Zinc,
                  Pupil=AshMotorArt::Tread, Venom=AshMotorArt::Hide+1, Bile=Venom+1;
    inline UMaterialInterface* Finish(int Index)
    {
        if (Index<Venom) return AshMotorArt::CoachFinish(Index);
        const TCHAR* Asset=Index==Venom?TEXT("M_ViperLime"):TEXT("M_ViperBile");
        const FString PathName=FString::Printf(TEXT("/Game/0_/Warehouse/Greyline/Materials/%s.%s"),Asset,Asset);
        return LoadObject<UMaterialInterface>(nullptr,*PathName);
    }

    inline double Radius(double T)
    {
        return 427.-118.*T-304.*FMath::SmoothStep(.58,1.,T);
    }

    inline V Path(double T)
    {
        // Ease inwards *after* each setback. A rounded square follows the
        // tower's corners better than a cylindrical helix. Keep the mast free.
        const double A=T*Tau*4.26, R=Radius(T), Z=3900.+T*12240.;
        const double S=FMath::Sin(A), C=FMath::Cos(A);
        const double Edge=FMath::Pow(S*S*S*S+C*C*C*C,-.25);
        const double Lower=FMath::SmoothStep(4350.,5750.,Z);
        const double Roof=FMath::SmoothStep(11330.,14360.,Z);
        const double Mast=FMath::SmoothStep(14040.,16140.,Z);
        return V(S*Edge*(1093.-139.*Lower-480.*Roof-212.*Mast+R),
                -C*Edge*(1473.-219.*Lower-732.*Roof-249.*Mast+R),Z);
    }

    struct FCarver : AshMotorArt::FCoach
    {
        UStaticMesh* Surface() { return Bake(Finish); }

        // A raised diamond of keratin with a second, chipped trailing face.
        void Shield(int Mat,V P,V Along,V Across,V Normal,double Length,double W,double Lift)
        {
            const V L=P-Along*Length*.56,R=P+Along*Length*.99;
            const V Rim[]={L,P-Along*(.22*Length)-Across*(W*.89),P+Along*(.22*Length)-Across*W,
                           R,P+Along*(.22*Length)+Across*W,P-Along*(.22*Length)+Across*(W*.89)};
            const V Spine=P+Normal*Lift+Along*Length*.15;
            for(int K=0;K<6;++K) Tri(Mat,Rim[K],Rim[(K+1)%6],Spine,P-Normal*Lift);
        }

        // A single fixed mesh for the coils. The underside and sides use
        // different scale rows, so the pattern wraps over the silhouette.
        UStaticMesh* Coil()
        {
            constexpr int Samples=264, Sides=18;
            V Last[Sides];
            for (int I=0;I<=Samples;++I)
            {
                const double T=double(I)/Samples, R=Radius(T);
                const V C=Path(T), Axis=(Path(FMath::Min(1.,T+.0005))-Path(FMath::Max(0.,T-.0005))).GetSafeNormal();
                const V Out=V::CrossProduct(Axis,V::UpVector).GetSafeNormal(), Up=V::CrossProduct(Out,Axis);
                V Ring[Sides];
                for (int K=0;K<Sides;++K)
                {
                    const double A=Tau*K/Sides;
                    Ring[K]=C+R*(FMath::Cos(A)*Out+.94*FMath::Sin(A)*Up);
                }
                if (I>0)
                {
                    const V Ref=(Path((I-1.)/Samples)+C)*.5;
                    for (int K=0;K<Sides;++K)
                    {
                        const int J=(K+1)%Sides;
                        const int Paint=(K>=11 && K<=15)?(I%3==0?Belly:Horn):(K==16 || K==1)?Obsidian:Scale;
                        Tri(Paint,Last[K],Last[J],Ring[J],Ref);
                        Tri(Paint,Ring[J],Ring[K],Last[K],Ref);
                    }
                }
                for(int K=0;K<Sides;++K) Last[K]=Ring[K];
                if (I==0 || I==Samples)
                    for(int K=0;K<Sides;++K)
                        Tri(Scale,Ring[K],Ring[(K+1)%Sides],C,C+(I==0?Axis:-Axis)*20.);
                if (I==Samples || R<35.) continue;
                const double Length=FMath::Min(R*.95,1.46*V::Dist(C,Path((I+1.)/Samples)));
                for (int K=-1;K<=4;++K)
                {
                    const double A=.505*K, CA=FMath::Cos(A), SA=FMath::Sin(A);
                    const V N=CA*Out+SA*Up,B=-SA*Out+CA*Up;
                    const V P=C+N*(R*.94)+Axis*(K%2==0?0.:.22*Length);
                    Shield((K==0 && I%7<3)?Obsidian:K==3?Horn:Scale,P,Axis,B,N,Length,R*.306,R*.199);
                    if ((K==1 || K==-1) && I%6<4)
                        Shield(K==1?Bile:Belly,P+N*R*.185,Axis,B,N,.614*Length,R*.108,R*.053);
                }
                if (I%4==0 && R>95.)
                {
                    const double H=(I%12==0?1.54:1.29)*R;
                    const V Root=C+Up*R*.84;
                    const V Peak=Root+Up*H*.45+Axis*Length*.71;
                    Rod(Obsidian,Root,Peak,R*.218,6,.13);
                    Rod(Bile,Root+Out*R*.203,Peak+Out*R*.03,R*.036,5,.30);
                }
            }
            return Surface();
        }

        UStaticMesh* Link()
        {
            // Local span is 200 cm. Overlapping lips close the outer bend.
            Loft(Scale,{{{-155,0,0},184,169},{{-115,0,0},295,262},{{-22,0,0},323,290},
                        {{94,0,0},312,279},{{149,0,0},237,210}},V::RightVector,V::UpVector,16);
            for (int I=0;I<12;++I)
            {
                const double A=Tau*I/12;
                const V N(0,FMath::Cos(A),FMath::Sin(A)), B(0,-N.Z,N.Y);
                const V Point=N*(306.-29.*N.Z*N.Z);
                Shield(N.Z<-.5?Belly:Obsidian,Point,-V::ForwardVector,B,N,155,109,56);
                if (I==1 || I==5)
                    Shield(Bile,Point+N*52.,-V::ForwardVector,B,N,109,31,22);
            }
            return Surface();
        }

        void Spike(int Mat,V Root,V Mid,V End,double R)
        {
            Rod(Mat,Root,Mid,R,8,.66);
            Rod(Mat,Mid,End,R*.67,8,.023);
        }
        UStaticMesh* Skull()
        {
            Loft(Scale,{{{-299,0,0},160,175},{{-87,0,23},338,288},{{195,0,93},475,323},
                {{438,0,108},465,290},{{682,0,78},367,196},{{915,0,51},315,154},
                {{1060,0,35},247,117},{{1120,0,30},135,75}},V::RightVector,V::UpVector,20,.71);
            Loft(Gum,{{{12,0,-177},270,23},{{340,0,-145},437,58},{{842,0,-99},316,41},
                {{1055,0,-63},182,25}},V::RightVector,V::UpVector,16,.62);
            // Angular brows, elliptical sockets, slit pupils and recurved fangs.
            for (double S : {-1.,1.})
            {
                const V Eye(605,386*S,144);
                const V N=V(.56,.83*S,.14).GetSafeNormal(), U=V(.83,-.56*S,0).GetSafeNormal(), Z=V::UpVector;
                auto Lens=[&](int Mat,double D,double W,double H)
                {
                    Loft(Mat,{{Eye+N*(D-26.),W*.81,H*.8},{Eye+N*D,W,H},{Eye+N*(D+24.),W*.68,H*.73}},
                        U-Z*.29,Z,16);
                };
                Lens(Pupil,10,151,90); Lens(Venom,32,123,66); Lens(Pupil,58,14,54);
                Spike(Obsidian,{754,321*S,192},{490,421*S,308},{97,565*S,556},87);
                Spike(Belly,{762,355*S,185},{490,482*S,284},{202,555*S,495},26);
                Spike(Tooth,{273,307*S,291},{-33,486*S,494},{-426,658*S,572},105);
                Spike(Horn,{285,422*S,102},{81,562*S,244},{-221,707*S,301},84);
                for(int K=0;K<4;++K)
                {
                    Spike(K%2?Horn:Scale,{532.-113*K,(372.+10*K)*S,21.-35*K},
                        {336.-122*K,516*S,-30.-46*K},{136.-149*K,554*S,-91.-76*K},66);
                }
                for(int K=0;K<3;++K)
                    Rod(Bile,{602.-69*K,423*S,24.-25*K},{489.-77*K,463*S,-71.-24*K},20.,6,.16);
                Spike(Tooth,{919,247*S,-48},{949,271*S,-226},{844,230*S,-423},58);
                Spike(Bile,{951,284*S,-79},{972,305*S,-212},{857,242*S,-413},13);
                for (int K=0;K<5;++K)
                {
                    const V P(797.-87*K,(269.+22*K)*S,-109.-11*K);
                    Rod(Tooth,P,P+V(-26,6*S,-108),26,7,.04);
                }
                Loft(Pupil,{{{911,139*S,169},21,18},{{979,135*S,171},57,44},{{1032,112*S,144},38,17}},V::RightVector,Z,10);
                Rod(Belly,{1039,195*S,118},{758,289*S,135},19.,6,.24);
            }
            for(int K=0;K<4;++K)
                Shield(K==1?Belly:Obsidian,{787.-181*K,0.,231.+51*K},-V::ForwardVector,V::RightVector,V::UpVector,177.,145.+17*K,73.);
            return Surface();
        }
        UStaticMesh* LowerJaw()
        {
            Loft(Obsidian,{{{0,0,-214},221,112},{{291,0,-274},375,115},{{732,0,-241},263,96},
                 {{992,0,-215},199,73},{{1068,0,-162},118,38}},V::RightVector,V::UpVector,16,.62);
            Loft(Gum,{{{142,0,-159},238,28},{{493,0,-163},297,47},{{971,0,-152},164,24}});
            for(double S:{-1.,1.})
            {
                for(int I=0;I<7;++I)
                {
                    V P(372.+89*I,(296.-20*I)*S,-175.);
                    Rod(Tooth,P,P+V(-13,2*S,98.),23,6,.03);
                }
                Rod(Bile,{958,177*S,-235},{338,348*S,-285},14.,6,.22);
            }
            return Surface();
        }
        // Each half has a ribbed fan with two surfaces. The head pose drives
        // the width of the hood while the throat is filling.
        UStaticMesh* Fans()
        {
            for (double S : {-1.,1.})
            {
                V Prev[4];
                for (int J=0;J<=16;++J)
                {
                    const double T=J/16., Spread=FMath::Sin(UE_DOUBLE_PI*T);
                    const V A(30.-340*T,218*S,356.-649*T);
                    const V B(-248.-418.*T+21.*(J%2),S*(396.+537.*Spread),516.-1061*T);
                    const V Plane(0.,S,0.);
                    const V Lip=FMath::Lerp(A,B,.92);
                    const V Mid=FMath::Lerp(A,B,.57)+V(138.,0,0);
                    const V Ridge=FMath::Lerp(A,B,.35)+V(132.,0,0);
                    V Row[]={A,Ridge,Mid,Lip};
                    if (J)
                    {
                        for(int I=0;I<3;++I)
                        {
                            const int Mat=(I==1 && (J==6 || J==7 || J==11 || J==12))?Bile:(I==2 && J%2)?Obsidian:Scale;
                            const V Back=V(64,0,0);
                            for (double Face : {-1.,1.})
                            {
                                Tri(Mat,Row[I],Prev[I+1],Row[I+1],Row[I]+Face*Back);
                                Tri(Mat,Prev[I+1],Row[I],Prev[I],Row[I]+Face*Back);
                            }
                        }
                        Rod(Belly,Prev[3],Lip,14.,5);
                    }
                    if (J%2==0)
                        Spike(Obsidian,A+Plane*4.,Mid+V(15,0,0),B+Plane*48.,42.);
                    for(int I=0;I<4;++I) Prev[I]=Row[I];
                }
            }
            return Surface();
        }
        UStaticMesh* Droplet()
        {
            Loft(Venom,{{{-275,0,0},3,3},{{-111,0,0},47,47},{{-14,0,0},87,87},{{59,0,0},68,68},{{89,0,0},4,4}});
            for(int I=0;I<7;++I)
            {
                const V Side=FRotator(0.,0.,I*51.43).RotateVector(V::UpVector);
                Rod(Bile,Side*(136.+I*5.)-V(340.+37.*I,0,0),Side*73.-V(11,0,0),9.,7,2.92);
            }
            return Surface();
        }
        UStaticMesh* Telegraph()
        {
            for(int I=0;I<36;++I)
            {
                const FRotator Rot(0.,I*10.,0.);
                Panel(Venom,Rot.Vector()*99.,V(4.2,14.7,5.),1.,V::ZeroVector,Rot);
                if (I%6==0)
                    for (double S : {-1.,1.})
                        Rod(Venom,Rot.RotateVector(V(81,11*S,0)),Rot.Vector()*67.,2.1,6);
            }
            Duct(Bile,V::ZeroVector,90.,88.,2.);
            return Surface();
        }
        UStaticMesh* Mist()
        {
            // An airborne burst sheds separate droplets in every direction.
            for(int I=0;I<83;++I)
            {
                const double Z=1.-(2.*I+1.)/83., R=FMath::Sqrt(1.-Z*Z);
                const V Direction(R*FMath::Cos(I*2.4),R*FMath::Sin(I*2.4),Z);
                const V Centre=Direction*(19.+(I*47)%77);
                const double Size=1.2+(I%7)*.47;
                Rod(I%5==0?Venom:Bile,Centre-Direction*Size,Centre+Direction*Size*1.9,Size,7,.33);
            }
            return Surface();
        }
        UStaticMesh* Splash()
        {
            Duct(Bile,V::ZeroVector,89.,.18,3.);
            for(int I=0;I<16;++I)
            {
                const V Side=FRotator(0.,I*22.5,0.).Vector();
                const double R=9.+I%6*3.2;
                const V P=Side*(77.+13.*FMath::Sin(1.62*I));
                Rod(Bile,P,P+V(0,0,6),R,9,.92);
                const V Bubble=Side*(15.+(I*23)%68)+V(0,0,1.);
                Rod(Venom,Bubble,Bubble+V(0.,0.,.53*R),.55*R,8,.32);
            }
            return Surface();
        }
    };

    inline void Build(AActor* Owner,Piece& Head,Piece& Jaw,Piece& Hood,TArray<Piece>& Neck,
                      Piece& Spit,Piece& Warning,Piece& Impact,Piece& Mist)
    {
        auto* Root=Owner->GetRootComponent();
        SiegeArt::Part(Owner,Root,FCarver().Coil());
        Head=SiegeArt::Part(Owner,Root,FCarver().Skull());
        Jaw=SiegeArt::Part(Owner,Head.Get(),FCarver().LowerJaw());
        Hood=SiegeArt::Part(Owner,Head.Get(),FCarver().Fans());
        auto* Joint=FCarver().Link();
        for(int I=0;I<12;++I) Neck.Add(SiegeArt::Part(Owner,Root,Joint));
        Spit=SiegeArt::Part(Owner,Root,FCarver().Droplet());
        Warning=SiegeArt::Part(Owner,Root,FCarver().Telegraph());
        Impact=SiegeArt::Part(Owner,Root,FCarver().Splash());
        Mist=SiegeArt::Part(Owner,Root,FCarver().Mist());
        for(auto* FX : {Spit.Get(),Warning.Get(),Impact.Get(),Mist.Get()})
        {
            FX->SetCastShadow(false);
            FX->SetHiddenInGame(true);
        }
    }

    inline void PoseNeck(const TArray<Piece>& Neck,const Piece& Head)
    {
        const V Origin=Path(0), End=Head->GetRelativeLocation(), Guide=Origin+V(-1310.,-24.,-230.);
        const V Stem=End-Head->GetRelativeRotation().Vector()*713.;
        V Last=Origin;
        for(int I=0;I<Neck.Num();++I)
        {
            const double T=(I+1.)/Neck.Num(), U=1.-T;
            const V P=Origin*(U*U*U)+Guide*(3*T*U*U)+Stem*(3*T*T*U)+End*(T*T*T);
            const V Axis=P-Last;
            const double Width=1.31-.54*T+.31*T*T;
            Neck[I]->SetRelativeTransform(FTransform(Axis.Rotation(),(P+Last)*.5,
                V(FMath::Max(.74,Axis.Size()/200.),Width,Width)));
            Last=P;
        }
    }
}
