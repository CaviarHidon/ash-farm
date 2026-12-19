#include "ExpeditionLoadout.h"
#include "CharacterAppearanceComponent.h"

#include "AshFarmInventorySubsystem.h"
#include "BasinAnimal.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/Controller.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

UExpeditionLoadoutComponent::UExpeditionLoadoutComponent()
{
    PrimaryComponentTick.bCanEverTick=false;
}

void UExpeditionLoadoutComponent::BeginPlay()
{
    Super::BeginPlay();
    AttachWeapon();
}

void UExpeditionLoadoutComponent::AttachWeapon()
{
    if (!bHasRifle || !IsValid(GetOwner()) || WeaponMesh) return;
    const FString ModelPath=TEXT("/Game/0_/Combat/SM_AssaultRifle.SM_AssaultRifle");
    UStaticMesh* Rifle=LoadObject<UStaticMesh>(nullptr,*ModelPath);
    if (!Rifle) return;
    APawn* OwnerPawn=Cast<APawn>(GetOwner());
    ACharacter* Character=OwnerPawn ? Cast<ACharacter>(OwnerPawn) : nullptr;
    if (!Character || !Character->GetMesh()) return;
    USkeletalMeshComponent* AttachMesh=Character->GetMesh();
    if (auto* Appearance=GetOwner()->FindComponentByClass<UCharacterAppearanceComponent>(); Appearance && Appearance->GetAppearanceMesh())
        AttachMesh=Appearance->GetAppearanceMesh();
    WeaponMesh=NewObject<UStaticMeshComponent>(GetOwner(),TEXT("ExpeditionRifle"));
    WeaponMesh->SetStaticMesh(Rifle);
    WeaponMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    WeaponMesh->SetGenerateOverlapEvents(false);
    WeaponMesh->SetCanEverAffectNavigation(false);
    WeaponMesh->SetCastShadow(true);
    WeaponMesh->SetupAttachment(AttachMesh,TEXT("Wrist.R"));
    WeaponMesh->SetRelativeLocation(FVector(9.f,5.f,1.f));
    WeaponMesh->SetRelativeRotation(FRotator(2.f,2.f,0.f));
    WeaponMesh->SetRelativeScale3D(FVector(.55f));
    WeaponMesh->RegisterComponent();
}

bool UExpeditionLoadoutComponent::Fire(FHitResult* OutHit)
{
    if (!bHasRifle || Ammo<=0 || GetWorld()->GetTimeSeconds()<NextShotTime) return false;
    auto* Pawn=Cast<APawn>(GetOwner());
    auto* Controller=Pawn ? Pawn->GetController() : nullptr;
    if (!Pawn || !Controller) return false;
    FVector Eye; FRotator Aim;
    Controller->GetPlayerViewPoint(Eye,Aim);
    FHitResult Hit;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(ExpeditionRifleTrace),false);
    Query.AddIgnoredActor(Pawn);
    --Ammo;
    NextShotTime=GetWorld()->GetTimeSeconds()+.22f;
    const bool bHit=GetWorld()->LineTraceSingleByChannel(Hit,Eye,Eye+Aim.Vector()*8500.f,ECC_Visibility,Query);
    if (bHit)
    {
        if (auto* Animal=Cast<ABasinAnimal>(Hit.GetActor()))
            Animal->ApplyCombatHit(35.f,Pawn);
        if (OutHit) *OutHit=Hit;
    }
    return true;
}

bool UExpeditionLoadoutComponent::TakeHit(float Damage,AActor* InstigatorActor)
{
    if (!FMath::IsFinite(Damage) || Damage<=0.f || GetWorld()->GetTimeSeconds()<InvulnerableUntil || Health<=0.f) return false;
    Health=FMath::Max(0.f,Health-Damage);
    InvulnerableUntil=GetWorld()->GetTimeSeconds()+.8f;
    if (Health<=0.f)
    {
        Health=25.f;
        if (auto* Pawn=Cast<APawn>(GetOwner()))
            if (AController* Controller=Pawn->GetController()) Controller->SetControlRotation(FRotator(-45.f,0,0));
        // The first slice uses a recoverable downed state rather than destroying Main's pawn.
    }
    return true;
}

int32 UExpeditionLoadoutComponent::Loot(FName ResourceId,int32 Quantity)
{
    if (ResourceId.IsNone() || Quantity<=0) return 0;
    if (ResourceId==TEXT("Weapon_Rifle"))
    {
        const int32 Added=bHasRifle?0:1;
        bHasRifle=true;
        AttachWeapon();
        return Added;
    }
    if (ResourceId==TEXT("Ammo_556"))
    {
        const int32 Added=FMath::Min(Quantity,300-Ammo);
        Ammo+=Added;
        return Added;
    }
    int32& Held=Carry.FindOrAdd(ResourceId);
    const int32 Added=FMath::Min(Quantity,999-Held);
    Held+=Added;
    return Added;
}

int32 UExpeditionLoadoutComponent::Deposit(UAshFarmInventorySubsystem* Inventory,FName ResourceId)
{
    if (!Inventory || ResourceId.IsNone() || ResourceId==TEXT("Weapon_Rifle") || ResourceId==TEXT("Ammo_556")) return 0;
    const int32 Held=GetCarryQuantity(ResourceId);
    if (Held<=0) return 0;
    if (!Inventory->HasResource(ResourceId))
    {
        FAshFarmResourceDefinition Definition;
        Definition.ResourceId=ResourceId;
        Definition.Category=ResourceId==TEXT("Water")?TEXT("Water"):ResourceId.ToString().StartsWith(TEXT("Seed_"))?TEXT("Seed"):TEXT("Material");
        Definition.DisplayName=FText::FromName(ResourceId);
        if (!Inventory->RegisterResource(Definition)) return 0;
    }
    const int32 Accepted=Inventory->AddResource(ResourceId,Held);
    if (Accepted>0)
    {
        int32& Count=Carry.FindChecked(ResourceId);
        Count-=Accepted;
        if (Count<=0) Carry.Remove(ResourceId);
    }
    return Accepted;
}

int32 UExpeditionLoadoutComponent::DepositAll(UAshFarmInventorySubsystem* Inventory)
{
    if (!Inventory) return 0;
    TArray<FName> Snapshot;
    Carry.GetKeys(Snapshot);
    int32 Accepted=0;
    for (FName Id:Snapshot) Accepted+=Deposit(Inventory,Id);
    return Accepted;
}

int32 UExpeditionLoadoutComponent::GetCarryQuantity(FName ResourceId) const
{
    return Carry.FindRef(ResourceId);
}
