#if WITH_EDITOR
#include "WidgetBlueprint.h"
#include "Blueprint/WidgetBlueprintGeneratedClass.h"
#include "Blueprint/WidgetTree.h"
#include "Components/NativeWidgetHost.h"
#include "FarmTerminal.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "UObject/SavePackage.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "HAL/IConsoleManager.h"

// Bootstrap only. Do not overwrite a designer's existing layout.
static FAutoConsoleCommand MakeGreyline(TEXT("Greyline.CreateLayout"), TEXT("Create the initial Greyline HUD asset"), FConsoleCommandDelegate::CreateLambda([]()
{
    const FString Path = TEXT("/Game/0_/UI/WBP_Greyline");
    if (FPackageName::DoesPackageExist(Path)) return;
    UPackage* P = CreatePackage(*Path);
    auto* BP = CastChecked<UWidgetBlueprint>(FKismetEditorUtilities::CreateBlueprint(UFarmTerminal::StaticClass(), P,
        TEXT("WBP_Greyline"), BPTYPE_Normal, UWidgetBlueprint::StaticClass(), UWidgetBlueprintGeneratedClass::StaticClass()));
    auto* Host = BP->WidgetTree->ConstructWidget<UNativeWidgetHost>(UNativeWidgetHost::StaticClass(), TEXT("ConsoleSurface"));
    Host->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
    BP->WidgetTree->RootWidget = Host;
    FKismetEditorUtilities::CompileBlueprint(BP);
    if (BP->Status == BS_Error) return;
    FAssetRegistryModule::AssetCreated(BP);
    FSavePackageArgs Options;
    Options.TopLevelFlags = RF_Public | RF_Standalone;
    UPackage::SavePackage(P, BP, *FPackageName::LongPackageNameToFilename(Path, FPackageName::GetAssetPackageExtension()), Options);
}));
#endif
