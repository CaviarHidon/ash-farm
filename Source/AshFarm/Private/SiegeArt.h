#pragma once

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"

namespace SiegeArt
{
    inline UMaterialInterface* Finish(const TCHAR* Name)
    {
        const TCHAR* Directory = FCString::Strncmp(Name,TEXT("circuit_"),8)==0
            ? TEXT("/Game/0_/Warehouse/Greyline/Materials") : TEXT("/Game/0_/Farmstead");
        const auto Path=FString::Printf(TEXT("%s/M_%s.M_%s"),Directory,Name,Name);
        return LoadObject<UMaterialInterface>(nullptr,*Path);
    }

    template<class T=UStaticMeshComponent>
    inline T* Part(AActor* Owner,USceneComponent* Parent,UStaticMesh* Mesh,UMaterialInterface* Material=nullptr)
    {
        auto* Component=NewObject<T>(Owner,NAME_None,RF_Transient);
        Component->SetupAttachment(Parent);
        Component->SetStaticMesh(Mesh);
        Component->SetCanEverAffectNavigation(false);
        Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Component->SetGenerateOverlapEvents(false);
        if (Material) Component->SetMaterial(0,Material);
        Component->RegisterComponent();
        return Component;
    }

    inline UStaticMesh* Shape(const TCHAR* Name)
    {
        return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"),Name,Name));
    }

    inline UStaticMeshComponent* Accent(AActor* Owner,USceneComponent* Parent,const TCHAR* Geometry,
        const TCHAR* Material,FVector Position,FVector Size,FRotator Angle=FRotator::ZeroRotator)
    {
        auto* Result=Part(Owner,Parent,Shape(Geometry),Finish(Material));
        Result->SetRelativeTransform(FTransform(Angle,Position,Size/100.));
        return Result;
    }
}
