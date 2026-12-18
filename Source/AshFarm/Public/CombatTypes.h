#pragma once

#include "CoreMinimal.h"
#include "CombatTypes.generated.h"

UENUM(BlueprintType)
enum class ECombatLootKind : uint8
{
    Supply,
    Ammunition,
    Weapon,
    Trophy
};

USTRUCT(BlueprintType)
struct ASHFARM_API FCombatLootEntry
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName ResourceId;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FName Category = TEXT("Combat");

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    int32 Quantity = 1;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    ECombatLootKind Kind = ECombatLootKind::Supply;

    UPROPERTY(EditAnywhere, BlueprintReadWrite)
    FText DisplayName;
};
