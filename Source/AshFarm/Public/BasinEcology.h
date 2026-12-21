#pragma once

#include "CoreMinimal.h"
#include "BasinCityWildlife.h"

// Seconds here are dilated world seconds. The season clock alone determines daylight and regrowth.
namespace Basin
{
    // The seven-day scenario shows gradual growth within the juvenile stage.
    inline float YoungScale(int32 Day) { return 1.f+.015f*FMath::Clamp(Day-1,0,6); }

    // A pawn's centre is already 96 cm above its feet. Allow ordinary jumps
    // and uneven trails, but ignore a flyover or a different level of a bridge.
    // The airborne predator keeps its original horizontal warning radius.
    inline float VisitorDistance(const FVector& Animal,const FVector& Visitor,bool AirbornePredator=false)
    {
        if (!AirbornePredator && FMath::Abs(Visitor.Z-Animal.Z)>400.) return MAX_flt;
        return static_cast<float>(FVector::Dist2D(Animal,Visitor));
    }

    struct FSenses
    {
        int32 Minute = 360;
        int32 Day = 1;
        FName Hazard;
        bool bDisturbed = false;
        bool bPreyOutside = false;
        bool bScoutWindow = false;
        bool bShadow = false;
        int32 FamilyCache = 0;
        float VisitorRange = MAX_flt;
        float TargetMark = 0.f;
    };

    struct FBehaviour
    {
        FName Species;
        FName Action = "Watch";
        float Hold = 0.f;
        float Alarm = 0.f;
        float Rest = 0.f;
        int32 Cached = 0;
        int32 Forage = 4;
        int32 LastDay = 1;
        bool bCarrying = false;
        bool bReturning = false;
        float PhaseLeft = 0.f;
        float Quarry = 0.f;
        bool bInbound = false;

        static bool IsBird(FName Kind)
        {
            if (const auto* City=CitySpecies(Kind)) return City->Airborne();
            return Kind=="Crane" || Kind=="Kite";
        }
        bool Flying() const { return IsBird(Species) || Species=="Moth" || Species=="Veil"; }
        bool Browser() const { return Species=="Ram" || Species=="Stag"; }
        bool Monster() const { return Species=="Maw" || Species=="Veil"; }

        // Telegraph, commit to the last seen position, then return to patrol.
        // No timer survives the local creature, and no hazard mutates the season clock.
        float Patrol(const FSenses& Seen, float Dt, float Mark, float End)
        {
            PhaseLeft=FMath::Max(0.f,PhaseLeft-Dt);
            if (Seen.Hazard=="AcidRain" || Seen.Hazard=="Sandstorm")
            {
                PhaseLeft=0.f;
                Action=Mark>.1f?"Withdraw":"Burrow";
                return Mark>.1f ? -245.f : 0.f;
            }
            const bool Charged=Seen.Hazard=="Radiation";
            const float Range=Charged ? 2080.f : 1320.f;
            if (Action=="Challenge")
            {
                if (Seen.VisitorRange>Range+280.f)
                {
                    Action="Recover";
                    PhaseLeft=2.5f;
                }
                else if (PhaseLeft<=0.f)
                {
                    Action="Rush";
                    PhaseLeft=2.6f;
                }
            }
            if (Action=="Rush")
            {
                if (PhaseLeft>0.f && FMath::Abs(Quarry-Mark)>28.f)
                    return FMath::Sign(Quarry-Mark)*FMath::Min(Charged?720.f:560.f,
                        FMath::Abs(Quarry-Mark)/FMath::Max(.001f,Dt));
                Action="Bellow";
                PhaseLeft=1.45f;
            }
            if (Action=="Bellow" && PhaseLeft<=0.f)
            {
                Action="Recover";
                PhaseLeft=6.f;
            }
            if (PhaseLeft>0.f) return 0.f;
            if (Seen.VisitorRange<=Range)
            {
                Action="Challenge";
                PhaseLeft=1.8f;
                Quarry=FMath::Clamp(Seen.TargetMark,0.f,End);
                return 0.f;
            }
            if (Mark>=End-.1f) bInbound=true;
            if (Mark<=.1f) bInbound=false;
            Action=Charged?"Enraged":"Patrol";
            return (bInbound?-1.f:1.f)*(Charged ? 246.f : 142.f);
        }

        // Angular speed and vertical offset for airborne species.
        FVector2D Air(const FSenses& Seen, float Dt)
        {
            const bool Storm=Seen.Hazard=="Sandstorm";
            const bool Rain=Seen.Hazard=="AcidRain";
            const bool Surge=Seen.Hazard=="Radiation";
            if (const auto* City=CitySpecies(Species))
            {
                if (Seen.bShadow || Surge) { Action="BreakAway"; return {City->Pace*1.35,390.}; }
                if (Storm || Rain) { Action="Windward"; return {City->Pace*.7,211.}; }
                if (!City->Active(Seen.Minute)) { Action="Glide"; return {City->Pace*.49,108.}; }
                if (Species=="Owl")
                {
                    Action=Seen.Minute%24<18?"Glide":"Thermal";
                    return {City->Pace,Action=="Glide"?-42.:140.};
                }
                if (Species=="Jackdaw")
                {
                    Action="Formation";
                    return {City->Pace,Seen.Minute%60<30?120.:0.};
                }
                const bool Dip=Species=="Bat"?Seen.Minute%12<3:Seen.Minute%37<14;
                Action=Dip?"Stoop":"Formation";
                return {City->Pace*(Dip?1.32:1.),Dip?-213.:44.};
            }
            if (Species=="Veil")
            {
                PhaseLeft=FMath::Max(0.f,PhaseLeft-Dt);
                if (Rain || Storm)
                {
                    Action="Ascend";
                    PhaseLeft=0.f;
                    return {.078,840.};
                }
                if (Action=="Resonate" && PhaseLeft<=0.f) { Action="Swoop"; PhaseLeft=3.f; }
                if (Action=="Swoop" && PhaseLeft<=0.f) { Action="Soar"; PhaseLeft=9.f; }
                if (PhaseLeft<=0.f && (Seen.VisitorRange<1750.f || Surge))
                {
                    Action="Resonate";
                    PhaseLeft=2.f;
                }
                if (PhaseLeft<=0.f) Action="Orbit";
                if (Action=="Resonate") return {.053,150.};
                if (Action=="Swoop") return {.205,-715.};
                return {.108,0.};
            }
            if (Species=="Kite")
            {
                if (Seen.bShadow || Surge) { Action="BreakAway"; return {.39,520.}; }
                if (Storm || Rain) { Action="Windward"; return {.19,230.}; }
                // The adult banks into a thermal, then trades height for speed.
                const int32 Leg=Seen.Minute%30;
                Action=Leg<12?"Thermal":Leg<26?"Glide":"Stoop";
                if (Leg<12) return {.27,245.};
                return Leg<26 ? FVector2D(.33,90.) : FVector2D(.52,-135.);
            }
            if (Species=="Crane")
            {
                if (Seen.bShadow || Surge) { Action="BreakAway"; return {.32,615.}; }
                if (Storm || Rain) { Action="Windward"; return {.14,310.}; }
                const bool Day=Seen.Minute>=330 && Seen.Minute<1150;
                Action=Day?"Formation":"Glide";
                return Day ? FVector2D(.233,0.) : FVector2D(.147,165.);
            }
            if (Rain || Storm) { Action="Fold"; return {.22,-76.}; }
            if (Seen.bShadow || Seen.bDisturbed) { Action="Scatter"; return {1.44,125.}; }
            const bool Glow=Surge || Seen.Minute<450 || Seen.Minute>=1080;
            Action=Surge?"Bloom":Glow?"Lure":"Hover";
            return Glow ? FVector2D(.91,18.) : FVector2D(.48,-28.);
        }

        static bool Awake(FName Kind, int32 Minute)
        {
            if (const auto* City=CitySpecies(Kind)) return City->Active(Minute);
            if (Kind == "Stag") return Minute>=360 && Minute<1080;
            if (Kind == "Ram")
                return (Minute >= 300 && Minute < 630) || (Minute >= 960 && Minute < 1170);
            if (Kind == "Armadillo") return Minute < 585 || Minute >= 1000;
            return Minute < 480 || Minute >= 1080;
        }

        // A companion has its own grounded lane, but reads its guide's progress
        // and signals. Only the independent foragers ever debit food or bank seeds.
        float Follow(const FSenses& Seen,float Dt,float Mark,float End,float Progress,
            FName Signal,bool Young,float Time)
        {
            const bool Beast=Species=="Maw", Fox=Species=="Fox", Digger=Species=="Armadillo";
            const bool Home=Mark<.1f;
            const auto* City=CitySpecies(Species);
            const float Pace=City?City->Pace:Beast?94.f:Fox?106.f:Digger?88.f:110.f;
            auto Approach=[&](float Fraction,float Speed)
            {
                const float Gap=End*FMath::Clamp(Fraction,0.f,1.f)-Mark;
                if (FMath::Abs(Gap)<.1f) return 0.f;
                return FMath::Sign(Gap)*FMath::Min(Speed,FMath::Abs(Gap)/FMath::Max(.001f,Dt));
            };
            if (!Seen.Hazard.IsNone() && !(Beast && Seen.Hazard=="Radiation"))
            {
                Alarm=0.f;
                if (Beast) Action=Home?"Burrow":"Withdraw";
                else if (!Home) Action="Retreat";
                else Action=Seen.Hazard=="Sandstorm"?"Hunker":Seen.Hazard=="Radiation"?"Shelter":"Cover";
                return Approach(0.f,Pace*1.95f);
            }
            if (Beast)
            {
                if (Signal=="Challenge" || Signal=="Rush" || Signal=="Bellow" || Seen.Hazard=="Radiation")
                {
                    Action=Young ? (Home?"Hide":"Flee") : "Shield";
                    return Approach(Young?0.f:1.f,Pace*1.7f);
                }
                Action=Young?"Play":"Nursery";
                return Approach(.48f+.36f*FMath::Sin(.69f*Time),Pace*.48f);
            }
            Alarm=Seen.bDisturbed || Seen.bShadow ? 4.f : FMath::Max(0.f,Alarm-Dt);
            if (Alarm>0.f)
            {
                if (Digger || Species=="Tortoise" || Species=="Porcupine")
                {
                    Action=Species=="Porcupine"?"Bristle":"Tuck";
                    return 0.f;
                }
                Action=Home?(Young?"Rest":"Guard"):"Flee";
                return Approach(0.f,Pace*2.2f);
            }
            if (!Awake(Species,Seen.Minute) || Signal=="Rest")
            {
                Action=Home?"Rest":"Return";
                return Approach(0.f,Pace);
            }
            if (Fox)
            {
                // Only the scout leaves to hunt. The other adult watches the den mouth.
                Action=Young?"Play":"Nursery";
                const float Excursion=Young ? .13f+.115f*FMath::Sin(Time*1.4f) :
                    Signal=="Trail" || Signal=="Sniff" ? .40f : .21f;
                return Approach(Excursion,Pace*.92f);
            }
            const bool Feeding=Signal=="Graze" || Signal=="Feed" || Signal=="Dig" ||
                Signal=="Scavenge" || Signal=="Snap";
            const float Target=Progress*(Young?.87f:.98f);
            if (Home && Target<.01f)
                Action=Young && Seen.FamilyCache>0 ? "Share" : Young?"Rest":"Guard";
            else if (FMath::Abs(Target*End-Mark)>End*.23f) Action="Regroup";
            else if (!Young) Action="Guard";
            else if (Feeding) Action="Practice";
            else Action=Signal=="Return" || Signal=="Cache"?"Return":"Follow";
            return Approach(Target,Pace*1.42f);
        }

        // Signed speed in cm/s. Negative travels towards the refuge. Food is wild and
        // local to this trail. A seed only counts as cached after a completed return.
        float Decide(const FSenses& Seen, float Dt, bool bHome, bool bAtFood)
        {
            const bool bFox = Species == "Fox";
            const bool bRam = Browser();
            const bool bDigger = Species == "Armadillo";
            const auto* City=CitySpecies(Species);
            const float Pace = City?City->Pace:Species=="Stag" ? 104.f : bRam ? 88.f : bFox ? 112.f : bDigger ? 82.f : 99.f;
            if (Seen.Day > LastDay && !bFox)
            {
                Forage = 4;
                LastDay = Seen.Day;
            }
            Alarm = Seen.bDisturbed || Seen.bShadow ? 4.f : FMath::Max(0.f, Alarm - Dt);
            Rest = FMath::Max(0.f, Rest - Dt);
            if (bHome && bCarrying)
            {
                bCarrying = false;
                ++Cached;
            }
            if (!Seen.Hazard.IsNone() || Alarm > 0.f)
            {
                Hold = 0.f;
                bReturning = bCarrying;
                if ((bDigger || Species=="Tortoise" || Species=="Porcupine") && Seen.Hazard.IsNone())
                {
                    Action=Species=="Porcupine"?"Bristle":"Tuck";
                    return 0.f;
                }
                if (bHome)
                {
                    Action = Seen.Hazard.IsNone() ? "Watch" : Seen.Hazard == "Sandstorm" ?
                        "Hunker" : Seen.Hazard == "Radiation" ? "Shelter" : "Cover";
                    return 0.f;
                }
                Action = Seen.Hazard.IsNone() ? "Flee" : "Retreat";
                return -Pace * (Seen.Hazard == "Sandstorm" ? 1.35f : 2.15f);
            }
            const bool bActive = Awake(Species, Seen.Minute);
            // Reserve half the patch for the second activity window. Otherwise all
            // four trips can consume the day's food before the first sunrise.
            const bool bConserve = !bFox && (Forage == 0 || (!City && Forage <= 2 && Seen.Minute < (Species=="Stag"?720:bRam ? 960 : bDigger ? 1000 : 1080)));
            // A scout can check a scent post between hunts. Deer walk their range
            // between meals. Neither action generates prey, food or deposits.
            if (bActive && Seen.bScoutWindow && !bReturning && Rest<=0.f &&
                ((bFox && !Seen.bPreyOutside) || ((Species=="Stag" || City) && bConserve)))
            {
                if (bAtFood)
                {
                    Action=bFox?"Sniff":"Watch";
                    return 0.f;
                }
                Action=bFox?"Scout":"Herd";
                return Pace*.62f;
            }
            if (!bActive || bConserve || (bFox && !Seen.bPreyOutside) || bReturning)
            {
                Hold = 0.f;
                if (!bHome)
                {
                    Action = bCarrying ? "Cache" : "Return";
                    return -Pace;
                }
                if (bReturning) Rest = bRam ? 4.f : bFox ? 7.f : 2.4f;
                bReturning = false;
                Action = bActive && !bConserve ? "Watch" : "Rest";
                return 0.f;
            }
            if (Rest > 0.f && bHome)
            {
                Action = "Watch";
                return 0.f;
            }
            if (!bAtFood)
            {
                Action = bFox ? "Trail" : bRam ? "Herd" : bDigger ? "Sniff" : "Gather";
                return bFox ? Pace * .74f : Pace;
            }
            Hold += Dt;
            Action = bFox ? "Sniff" : bRam ? "Graze" : bDigger ? "Dig" : "Feed";
            if (City)
                Action=Species=="Raccoon"?"Scavenge":Species=="Boar"?"Dig":Species=="Skink"?"Snap":"Graze";
            if (Hold >= (bFox ? 2.f : bRam ? 9.f : bDigger ? 4.5f : 1.55f))
            {
                Hold = 0.f;
                bReturning = true;
                if (!bFox) --Forage;
                bCarrying = Species == "Jerboa";
            }
            return 0.f;
        }
    };
}
