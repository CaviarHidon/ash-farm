#include "BasinAnimal.h"
#include "Components/StaticMeshComponent.h"

void ABasinAnimal::ShapeYoung()
{
    // Apply once at the exported pivots. Body owns the overall size and the
    // stride solver still sees the original hip, knee and foot geometry.
    const auto Shape = [this](FName Key, const FVector& Scale)
    {
        if (auto* Part = Parts.Find(Key))
            (*Part)->SetRelativeScale3D(Scale);
    };
    const auto Pair = [&Shape](FName Left, FName Right, const FVector& Scale)
    {
        Shape(Left,Scale);
        Shape(Right,Scale);
    };

    const FName Kind = Life.Species;
    if (const auto* City=Basin::CitySpecies(Kind); City && !City->Airborne())
    {
        Shape("Head",FVector(1.05,1.12,1.11));
        Shape("Tail",FVector(.77,.94,.87));
        Shape("Crest",FVector(.83,1.,.6));
    }
    else if (Kind=="Ram")
    {
        // Muzzle, beard and the spiral crest share one mesh.
        Shape("Head",FVector(.89,1.03,.81));
        Shape("Tail",FVector(.74,1.,.88));
    }
    else if (Kind=="Stag")
    {
        Parts["Antlers"]->SetVisibility(false);
        Shape("Head",FVector(1.03,1.12,1.08));
        Pair("EarL","EarR",FVector(1.12));
        Shape("Tail",FVector(.75,.9,.85));
    }
    else if (Kind=="Jerboa")
    {
        Shape("Head",FVector(1.10));
        Pair("EarL","EarR",FVector(1.04,1.,.81));
        Shape("Tail",FVector(.75,1.,.91));
    }
    else if (Kind=="Fox")
    {
        Shape("Head",FVector(.92,1.17,1.10));
        Pair("EarL","EarR",FVector(1.06,1.07,.85));
        Shape("Tail",FVector(.69,.93,.90));
    }
    else if (Kind=="Armadillo")
    {
        Shape("Head",FVector(.88,1.11,1.06));
        Shape("Tail",FVector(.65,1.,.87));
    }
    else if (Kind=="Maw")
    {
        // Jaw pitch pivots about Y. Equal X/Z scales keep the bite aligned.
        Shape("Head",FVector(1.04,1.15,1.04));
        Shape("Tail",FVector(.68,.94,.87));
    }
    else if (Kind=="Moth")
    {
        // The hindwings are independent here. Shorten their trailing ribbons.
        Shape("Head",FVector(1.13));
        Pair("WingL","WingR",FVector(.96,.85,1.));
        Pair("TipL","TipR",FVector(.72,.87,1.));
        Shape("Tail",FVector(.80,1.06,1.06));
    }
    else if (Basin::FBehaviour::IsBird(Kind) || Kind=="Veil")
    {
        // Outer wings rotate around local X and inherit the inner span's
        // scale. Keep the Y/Z plane circular so the wrists stay closed.
        Pair("WingL","WingR",FVector(1.,.93,.93));
        Pair("TipL","TipR",FVector(1.,.83,1.));
        if (Kind!="Veil")
        {
            Shape("Head",FVector(.82,1.12,1.10));
            Shape("Tail",FVector(.76,1.,1.));
        }
        else
        {
            Shape("Head",FVector(1.06,1.07,.86));
            Pair("TendrilL","TendrilR",FVector(.84,.88,.68));
            Shape("Tail",FVector(.69,1.,1.));
        }
    }
}
