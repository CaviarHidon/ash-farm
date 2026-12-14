#pragma once

#include "CoreMinimal.h"

// Seconds here are dilated world seconds. The season clock alone determines daylight and regrowth.
namespace Basin
{
    struct FSenses
    {
        int32 Minute = 360;
        int32 Day = 1;
        FName Hazard;
        bool bDisturbed = false;
        bool bPreyOutside = false;
        bool bShadow = false;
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

        bool Flying() const { return Species=="Crane" || Species=="Moth" || Species=="Veil"; }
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

        // Angular speed and vertical offset for the three airborne species.
        FVector2D Air(const FSenses& Seen, float Dt)
        {
            const bool Storm=Seen.Hazard=="Sandstorm";
            const bool Rain=Seen.Hazard=="AcidRain";
            const bool Surge=Seen.Hazard=="Radiation";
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
            if (Kind == "Ram")
                return (Minute >= 300 && Minute < 630) || (Minute >= 960 && Minute < 1170);
            if (Kind == "Armadillo") return Minute < 585 || Minute >= 1000;
            return Minute < 480 || Minute >= 1080;
        }

        // Signed speed in cm/s. Negative travels towards the refuge. Food is wild and
        // local to this trail. A seed only counts as cached after a completed return.
        float Decide(const FSenses& Seen, float Dt, bool bHome, bool bAtFood)
        {
            const bool bFox = Species == "Fox";
            const bool bRam = Species == "Ram";
            const bool bDigger = Species == "Armadillo";
            const float Pace = bRam ? 88.f : bFox ? 112.f : bDigger ? 82.f : 99.f;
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
                if (bDigger && Seen.Hazard.IsNone())
                {
                    Action="Tuck";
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
            const bool bConserve = !bFox && (Forage == 0 || (Forage <= 2 && Seen.Minute < (bRam ? 960 : bDigger ? 1000 : 1080)));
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
