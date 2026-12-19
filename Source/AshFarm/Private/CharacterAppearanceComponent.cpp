#include "CharacterAppearanceComponent.h"

#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Character.h"
#include "Misc/PackageName.h"

UCharacterAppearanceComponent::UCharacterAppearanceComponent()
{
    PrimaryComponentTick.bCanEverTick=false;
}

void UCharacterAppearanceComponent::BeginPlay()
{
    Super::BeginPlay();
    ApplyMesh(Look);
}

USkeletalMesh* UCharacterAppearanceComponent::LoadLookMesh(EGreylineCharacterLook NewLook) const
{
    // Some upstream checkouts contain only the mesh packages. Keep the
    // character's working animation blueprint until its suit rig is available.
    const TCHAR* Rig=NewLook==EGreylineCharacterLook::Astronaut
        ? TEXT("/Game/0_/Characters/Astronaut_CC0_Skeleton")
        : TEXT("/Game/0_/Characters/SWAT_CC0_Skeleton");
    if (!FPackageName::DoesPackageExist(Rig)) return nullptr;
    const TCHAR* Path=NewLook==EGreylineCharacterLook::Astronaut
        ? TEXT("/Game/0_/Characters/SK_Astronaut_CC0.SK_Astronaut_CC0")
        : TEXT("/Game/0_/Characters/SK_SWAT_CC0.SK_SWAT_CC0");
    return LoadObject<USkeletalMesh>(nullptr,Path);
}

bool UCharacterAppearanceComponent::ApplyMesh(EGreylineCharacterLook NewLook)
{
    ACharacter* Character=Cast<ACharacter>(GetOwner());
    if (!Character || !Character->GetMesh()) return false;
    USkeletalMesh* Mesh=LoadLookMesh(NewLook);
    if (!Mesh || !Mesh->GetSkeleton()) return false;
    if (!AppearanceMesh)
    {
        AppearanceMesh=NewObject<USkeletalMeshComponent>(GetOwner(),TEXT("GreylineCharacterAppearance"));
        AppearanceMesh->SetupAttachment(Character->GetRootComponent());
        Character->GetMesh()->SetVisibility(false);
        AppearanceMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        AppearanceMesh->SetGenerateOverlapEvents(false);
        AppearanceMesh->SetCanEverAffectNavigation(false);
        AppearanceMesh->SetCastShadow(true);
        AppearanceMesh->RegisterComponent();
    }
    AppearanceMesh->SetSkeletalMesh(Mesh);
    // The imported suit's feet sit at local Z=0; the Character capsule origin is at half height.
    AppearanceMesh->SetRelativeLocation(FVector(0,0,-96));
    AppearanceMesh->SetRelativeRotation(FRotator::ZeroRotator);
    AppearanceMesh->SetRelativeScale3D(FVector(Scale));
    AppearanceMesh->SetLeaderPoseComponent(Character->GetMesh());
    return true;
}

bool UCharacterAppearanceComponent::SetLook(EGreylineCharacterLook NewLook)
{
    if (!ApplyMesh(NewLook)) return false;
    Look=NewLook;
    return true;
}
