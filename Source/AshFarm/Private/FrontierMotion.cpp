#include "BasinAnimal.h"
#include "Components/StaticMeshComponent.h"

void ABasinAnimal::Fly(float Dt, const Basin::FSenses& Seen)
{
    const bool Veil=Life.Species=="Veil";
    const bool Moth=Life.Species=="Moth";
    FVector2D Motion=FVector2D::ZeroVector;
    if (const auto* Head=Guide.Get())
    {
        // Read the leader's phase after its tick. Integrating every member separately
        // would let even a one-frame alarm delay gradually break the formation.
        OrbitPhase=Head->OrbitPhase+PhaseOffset;
        const FName Signal=Head->Life.Action;
        if (Veil)
        {
            const bool Diving=Signal=="Resonate" || Signal=="Swoop";
            Life.Action=Signal=="Ascend" ? "Ascend" :
                Diving ? (bYoung?"StayHigh":"Shield") : (bYoung?"LearnFlight":"Escort");
            Motion.Y=Signal=="Ascend"?840.:Diving?(bYoung?430.:145.):0.;
        }
        else if (Life.Species=="Kite" && (Signal=="Stoop" || Signal=="Thermal" || Signal=="Glide"))
        {
            Life.Action=bYoung?"LearnFlight":"Escort";
            Motion.Y=Signal=="Thermal"?230.:bYoung?140.:65.;
        }
        else
        {
            Motion=Life.Air(Seen,Dt);
            if (Signal=="Formation" || Signal=="Lure" || Signal=="Hover")
                Life.Action=bYoung?"LearnFlight":"Escort";
        }
    }
    else
    {
        Motion=Life.Air(Seen,Dt);
        OrbitPhase=FMath::Fmod(OrbitPhase+float(Motion.X)*Dt,UE_TWO_PI);
    }
    Time+=Dt;
    const auto* City=Basin::CitySpecies(Life.Species);
    if (Life.Species=="Kite" || City)
        Display=FMath::FInterpTo(Display,Life.Action=="Stoop"?1.f:0.f,Dt,5.f);
    const float OldLift=FlightLift;
    FlightLift=FMath::FInterpTo(FlightLift,float(Motion.Y),Dt,Veil?1.3f:2.8f);
    const float S=FMath::Sin(OrbitPhase), C=FMath::Cos(OrbitPhase);
    const float Rate=City?City->Stride*(Life.Action=="BreakAway"?1.24f:1.f):Veil ? (Life.Action=="Swoop"?3.6f:1.72f) :
        Moth ? (Life.Action=="Scatter"?36.f:22.f) : (Life.Action=="BreakAway"?15.3f:10.4f);
    WingPhase=FMath::Fmod(WingPhase+Dt*Rate*(bYoung?1.18f:1.f),UE_TWO_PI);
    const float Bob=(Veil?17.f:Moth?2.f:5.f)*FMath::Sin(WingPhase-.6f);
    const FVector P=Centre+Radii*FVector(C,S,2.f*C*S)+FVector(0,0,FlightLift+Bob);
    const FVector Tangent(-Radii.X*S,Radii.Y*C,2.*Radii.Z*(C*C-S*S));
    Facing=Tangent.Rotation().Yaw;
    const float Tilt=FMath::Clamp((FlightLift-OldLift)/FMath::Max(.001f,Dt)*(Veil?.028f:Moth?.07f:.022f),-22.f,16.f);
    PitchOnSlope=FMath::FInterpTo(PitchOnSlope,Tilt+float(Tangent.Rotation().Pitch)*.55f,Dt,4.f);
    const float Bank=(City?City->Pace*43.f:Veil?6.f:Moth?13.f:Life.Species=="Kite"?19.f:9.f)+4.f*S;
    SetActorLocationAndRotation(P,FRotator(PitchOnSlope,Facing,Bank));
}

void ABasinAnimal::PoseFlight()
{
    const bool Veil=Life.Species=="Veil";
    const bool Moth=Life.Species=="Moth";
    const float Beat=FMath::Sin(WingPhase);
    const float Follow=FMath::Sin(WingPhase-.86f);
    const bool Glide=Life.Action=="Glide" || Life.Action=="Swoop" ||
        (Life.Species=="Kite" && Life.Action!="BreakAway" && Life.Action!="Windward" &&
            (Life.Action!="LearnFlight" || FMath::Sin(Time)>.3f));
    const float Sweep=Life.Species=="Kite" || Basin::CitySpecies(Life.Species) ?19.f*Display:0.f;
    const bool Fold=Life.Action=="Fold";
    const float Spread=Life.Action=="Resonate" ? 18.f : 0.f;
    const float Arc=Veil ? Spread+Beat*(Glide?3.f:11.f) :
        Moth ? (Fold?50.f:14.f)+Beat*(Fold?9.f:39.f) : 4.f+Beat*(Glide?4.f:24.f);
    const float Tip=Moth ? (Fold?44.f:8.f)+Follow*(Fold?6.f:26.f) :
        Follow*(Glide?3.f:Veil?12.f:16.f)-3.f;
    for (const bool Left : {true,false})
    {
        const float Side=Left ? 1.f : -1.f;
        Parts[Left?"WingL":"WingR"]->SetRelativeRotation(FRotator(0,-Side*Sweep,Side*Arc));
        Parts[Left?"TipL":"TipR"]->SetRelativeRotation(FRotator(0,0,Side*Tip));
        if (Veil)
            Parts[Left?"TendrilL":"TendrilR"]->SetRelativeRotation(FRotator(
                9.f*Follow,Side*(Spread*.6f+7.f*FMath::Sin(Time*1.45f)),0));
    }
    Parts["Head"]->SetRelativeRotation(FRotator(3.f*Beat-Spread*.4f,5.f*FMath::Sin(Time*1.9f),0));
    Parts["Tail"]->SetRelativeRotation(FRotator((Veil?9.f:5.f)*Follow,8.f*FMath::Sin(Time*1.58f),0));
}

void ABasinAnimal::PoseFrontier(float Dt)
{
    const bool Maw=Life.Species=="Maw";
    const float Phase=Cycle*UE_TWO_PI;
    const float Sway=Gait*FMath::Sin(Phase);
    const float Breath=FMath::Sin(Time*(Maw?2.25f:4.f));
    const bool Flaring=Life.Action=="Challenge" || Life.Action=="Bellow";
    Display=FMath::FInterpTo(Display,Flaring?1.f:Life.Action=="Rush"?.43f:0.f,Dt,6.f);
    SetActorRotation(FRotator(PitchOnSlope,Facing,0));
    auto* Body=Parts["Body"].Get();
    Body->SetRelativeScale3D(FVector(1.,1.,1.-Crouch*(Maw?.18:.23))*SizeFactor);
    auto* Head=Parts["Head"].Get();
    if (Maw)
    {
        Head->SetRelativeRotation(FRotator(12.f*Display+2.f*Breath-8.f*Crouch,
            (1.f-Gait)*9.f*FMath::Sin(Time*1.7f),4.f*Sway));
        Parts["Jaw"]->SetRelativeRotation(FRotator(-3.f-1.8f*Breath-23.f*Display,0,0));
        Parts["Tail"]->SetRelativeRotation(FRotator(-3.f*Breath,8.f*Sway+7.f*FMath::Sin(Time*1.6f),0));
    }
    else
    {
        Head->SetRelativeLocation(Joints["Head"]+FVector(-12.f*Crouch,0,-4.f*Crouch));
        Head->SetRelativeRotation(FRotator(Breath*2.f-Feeding*19.f-Crouch*13.f,
            (1.f-Crouch)*7.f*FMath::Sin(Time*2.7f),0));
        Parts["Tail"]->SetRelativeRotation(FRotator(-Crouch*6.f,10.f*Sway+8.f*Breath+Crouch*29.f,0));
    }
    // Alternating support triangles on the six-legged animal. Each planted
    // foot is evaluated from the export pivots so the body follows the stride.
    static const FName Upper[]={"FL","FR","BL","BR","ML","MR"};
    static const FName Lower[]={"FLL","FRL","BLL","BRL","MLL","MRL"};
    static const float PadX[]={201.f,201.f,-148.f,-148.f,-7.f,-7.f};
    float Lowest=MAX_flt;
    for (int32 I=0; I<(Maw?6:4); ++I)
    {
        const float Side=(I%2==0?1.f:-1.f);
        const float Sign=(Maw ? I<4 : I<2)?Side:-Side;
        const float Swing=Gait*FMath::Max(0.f,Sign*FMath::Cos(Phase));
        const float Dig=(!Maw && I<2 && Life.Action=="Dig") ? Side*27.f*FMath::Sin(Time*13.f) : 0.f;
        const float Bend=Maw ? -22.f*Swing : 0.f;
        const float Step=Sign*Sway*(Maw?13.f:24.f)+Dig-Bend*.55f;
        const FRotator HipRotation(Step,0,0);
        Parts[Upper[I]]->SetRelativeRotation(HipRotation);
        const FVector Hip=Joints[Upper[I]];
        if (Maw)
        {
            Parts[Lower[I]]->SetRelativeRotation(FRotator(Bend,0,0));
            const FVector Knee=Joints[Lower[I]];
            const FVector Ankle=Hip+HipRotation.RotateVector(Knee-Hip)+
                FRotator(Step+Bend,0,0).RotateVector(FVector(PadX[I],Knee.Y,0)-Knee);
            Lowest=FMath::Min(Lowest,float(Ankle.Z));
        }
        else
        {
            const FVector Paw=Hip+HipRotation.RotateVector(FVector(4,0,-Hip.Z));
            Lowest=FMath::Min(Lowest,float(Paw.Z));
        }
    }
    Body->SetRelativeLocation(FVector(0,0,-Lowest*SizeFactor));
}
