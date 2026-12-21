#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "CharacterAppearanceComponent.generated.h"

class USkeletalMeshComponent;
class USkeletalMesh;
class ACharacter;

UENUM(BlueprintType)
enum class EGreylineCharacterLook : uint8
{
    Astronaut,
    SWAT
};

UCLASS(ClassGroup=(Greyline), meta=(BlueprintSpawnableComponent))
class ASHFARM_API UCharacterAppearanceComponent : public UActorComponent
{
    GENERATED_BODY()
public:
    UCharacterAppearanceComponent();
    virtual void BeginPlay() override;

    UFUNCTION(BlueprintCallable,Category="Greyline|Character")
    bool SetLook(EGreylineCharacterLook NewLook);
    UFUNCTION(BlueprintPure,Category="Greyline|Character")
    EGreylineCharacterLook GetLook() const { return Look; }
    UFUNCTION(BlueprintPure,Category="Greyline|Character")
    USkeletalMeshComponent* GetAppearanceMesh() const { return AppearanceMesh; }

private:
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> AppearanceMesh;
    UPROPERTY(EditAnywhere,Category="Greyline|Character") EGreylineCharacterLook Look=EGreylineCharacterLook::Astronaut;
    UPROPERTY(EditAnywhere,Category="Greyline|Character") float Scale=1.0f;
    USkeletalMesh* LoadLookMesh(EGreylineCharacterLook NewLook) const;
    bool ApplyMesh(EGreylineCharacterLook NewLook);
};
