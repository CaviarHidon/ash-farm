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

        static bool Awake(FName Kind, int32 Minute)
        {
            if (Kind == "Ram")
                return (Minute >= 300 && Minute < 630) || (Minute >= 960 && Minute < 1170);
            return Minute < 480 || Minute >= 1080;
        }

        // Signed speed in cm/s. Negative travels towards the refuge. Food is wild and
        // local to this trail. A seed only counts as cached after a completed return.
        float Decide(const FSenses& Seen, float Dt, bool bHome, bool bAtFood)
        {
            const bool bFox = Species == "Fox";
            const bool bRam = Species == "Ram";
            const float Pace = bRam ? 88.f : bFox ? 112.f : 99.f;
            if (Seen.Day > LastDay && !bFox)
            {
                Forage = 4;
                LastDay = Seen.Day;
            }
            Alarm = Seen.bDisturbed ? 4.f : FMath::Max(0.f, Alarm - Dt);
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
            const bool bConserve = !bFox && (Forage == 0 || (Forage <= 2 && Seen.Minute < (bRam ? 960 : 1080)));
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
                Action = bFox ? "Trail" : bRam ? "Herd" : "Gather";
                return bFox ? Pace * .74f : Pace;
            }
            Hold += Dt;
            Action = bFox ? "Sniff" : bRam ? "Graze" : "Feed";
            if (Hold >= (bFox ? 2.f : bRam ? 9.f : 1.55f))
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
