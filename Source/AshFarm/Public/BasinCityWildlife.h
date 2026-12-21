#pragma once

#include "CoreMinimal.h"

namespace Basin
{
    // One profile drives the guide, the scheduler, the pose clock and camera fit.
    // Time ranges wrap at midnight. Distances and velocities use world centimetres.
    struct FCitySpecies
    {
        FName Kind;
        const TCHAR* Name;
        const TCHAR* Window;
        const TCHAR* Notes;
        int32 Wake;
        int32 Sleep;
        float Pace;     // ground speed or angular speed
        float Stride;   // ground stride or wing frequency
        float Alert;
        float Radius;
        float HalfHeight;
        bool Airborne() const { return Alert==0; }
        bool Active(int32 Minute) const
        {
            return Wake<Sleep ? Minute>=Wake && Minute<Sleep : Minute>=Wake || Minute<Sleep;
        }
    };

    inline TConstArrayView<FCitySpecies> CityCatalogue()
    {
        static const FCitySpecies Guide[]={
            {"Raccoon",TEXT("Railyard Raccoon"),TEXT("Night"),
                TEXT("A dark eye mask and ringed tail give away this night scavenger. Kits copy the guard."),
                1050,390,95,51,400,69,24},
            {"Boar",TEXT("Cinder Boar"),TEXT("Dusk to dawn"),
                TEXT("Ivory tusks turn over hard soil. Piglets follow the furrows left by their parents."),
                980,515,108,80,540,84,38},
            {"Hare",TEXT("Signal Hare"),TEXT("Morning"),
                TEXT("Tall rust-colored ears pick up footfalls. The family bounds back at the first alarm."),
                290,675,146,101,665,49,32},
            {"Skink",TEXT("Sunfin Skink"),TEXT("Midday"),
                TEXT("A saw-toothed crest warms in daylight. A long tail balances the low, weaving gait."),
                485,1020,84,36,285,88,16},
            {"Tortoise",TEXT("Mosaic Tortoise"),TEXT("Day"),
                TEXT("Hexagonal plates cover its back. It pulls its head in when a visitor comes too close."),
                365,1040,32,27,290,58,22},
            {"Porcupine",TEXT("Wireback Porcupine"),TEXT("Night"),
                TEXT("Striped quills rise across the back. The family braces in place when startled."),
                1090,465,61,44,395,61,32},
            {"Jackdaw",TEXT("Signal Jackdaw"),TEXT("Day"),
                TEXT("Pale collars flash as the flock changes height on the hour above the city."),
                340,1070,.39f,21,0,66,34},
            {"Bat",TEXT("Copper Bat"),TEXT("Night"),
                TEXT("Copper wing fingers stretch a dark membrane. At night the colony dives in short bursts."),
                1080,330,.52f,29,0,72,36},
            {"Owl",TEXT("Bell Tower Owl"),TEXT("Dusk to dawn"),
                TEXT("A pale facial disc frames amber eyes. Broad wings hold a long silent glide."),
                1020,415,.24f,10,0,103,46},
            {"Swallow",TEXT("Forktail Swallow"),TEXT("Day"),
                TEXT("Two tail streamers steer this fast flyer through long dives over rooftops."),
                365,1100,.58f,26,0,58,29}
        };
        return MakeArrayView(Guide);
    }

    inline const FCitySpecies* CitySpecies(FName Name)
    {
        for (const FCitySpecies& Entry:CityCatalogue())
            if (Name==Entry.Kind) return &Entry;
        return nullptr;
    }
}
