#include "FarmHighlightComponent.h"

#include "Components/StaticMeshComponent.h"

UFarmHighlightComponent::UFarmHighlightComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

void UFarmHighlightComponent::SetHighlighted(bool bHighlighted)
{
    bSelected = bHighlighted;
    AActor* Owner = GetOwner();
    if (!IsValid(Owner))
    {
        return;
    }
    TArray<UStaticMeshComponent*> Meshes;
    Owner->GetComponents<UStaticMeshComponent>(Meshes);
    for (UStaticMeshComponent* Mesh : Meshes)
    {
        if (IsValid(Mesh) && Mesh->GetStaticMesh())
        {
            Mesh->SetRenderCustomDepth(bHighlighted);
            Mesh->SetCustomDepthStencilValue(1);
        }
    }
}
