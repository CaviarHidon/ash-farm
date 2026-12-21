#if WITH_DEV_AUTOMATION_TESTS
#include "../BasinSelection.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinRangeBudget,"AshFarm.Fauna.RangeBudget",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinRangeBudget::RunTest(const FString& Parameters)
{
    TArray<Basin::FCandidate> Pool={
        {1,"Ram",4,2000.,true,true},{3,"Jerboa",5,1900.,false,false},{5,"Fox",4,2150.,false,false},
        {6,"Armadillo",4,2400.,false,false},{7,"Crane",6,2000.,false,false},{9,"Moth",7,1100.,false,false},
        {11,"Maw",4,6100.,false,false},{12,"Veil",4,7000.,false,false},{1030,"Stag",4,8500.,false,false},
        {1100,"Kite",3,5500.,false,false},{1230,"Armadillo",3,9200.,false,false}
    };
    TSet<int32> Seen;
    bool Coexists=false;
    for (int32 Day=1;Day<=7;++Day)
    {
        for (int32 Minute=0;Minute<1440;Minute+=90)
        {
            const auto Group=Basin::SelectFamilies(Pool,Day,Minute);
            int32 Near=0,Monsters=0,Count=0;
            for (const auto& C:Pool)
            {
                if (!Group.Contains(C.Id)) continue;
                Seen.Add(C.Id);
                Count+=C.Size;
                Near+=C.Range<Basin::NearbyRadius;
                Monsters+=C.Species=="Maw" || C.Species=="Veil";
            }
            Coexists|=Group.Contains(3) && Group.Contains(5);
            TestTrue(TEXT("Never splits a protected family"),Group.Contains(1));
            TestTrue(TEXT("Total and local budgets"),Count<=24 && Group.Num()<=7 && Near<=3 && Monsters<=1);
            TestTrue(TEXT("No pressure to fill all slots"),Count<=Basin::TargetSize((Day-1)*16+Minute/90));
            TestTrue(TEXT("Stable within one window"),Group==Basin::SelectFamilies(Pool,Day,Minute+89));
        }
    }
    TestTrue(TEXT("Changing family line-up"),Seen.Num()>=8);
    TestTrue(TEXT("Rodents and foxes can interact"),Coexists);
    const auto Held=Basin::SelectFamilies({{1,"Ram",4,1000.,true,true},
        {7,"Crane",6,2500.,true,true},{9,"Moth",7,1700.,true,true},
        {3,"Jerboa",5,6800.,true,true},{11,"Maw",4,5000.,false,false}},1,360);
    TestTrue(TEXT("Nearby families may exceed target but never hard cap"),
        Held.Num()==4 && Held.Contains(1) && Held.Contains(7) && Held.Contains(9) && Held.Contains(3));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinWildDensity,"AshFarm.Fauna.WildDensity",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinWildDensity::RunTest(const FString& Parameters)
{
    const TArray<Basin::FCandidate> OpenGround={
        {1010,"Ram",4,5500.,false,false},{1020,"Moth",5,6600.,false,false},
        {1030,"Stag",4,8700.,false,false},{1040,"Jerboa",3,11800.,false,false},
        {1050,"Fox",4,15600.,false,false},{1100,"Kite",3,16300.,false,false},
        {1120,"Armadillo",3,17200.,false,false},{1200,"Crane",3,18900.,false,false}
    };
    int32 Peak=0;
    for (int32 Minute=0;Minute<1440;Minute+=90)
    {
        const auto Group=Basin::SelectFamilies(OpenGround,1,Minute);
        int32 Animals=0;
        for (const auto& C:OpenGround) if (Group.Contains(C.Id)) Animals+=C.Size;
        Peak=FMath::Max(Peak,Animals);
        TestTrue(TEXT("Fill open ground without exceeding the current target"),
            Animals>=16 && Animals<=Basin::TargetSize(Minute/90));
    }
    TestTrue(TEXT("The expanded range can exceed the previous cap"),Peak>18);

    const auto Distant=Basin::SelectFamilies({
        {2950,"Kite",4,4000.,true,true},{3020,"Kite",3,14000.,false,false},
        {3140,"Kite",3,18500.,false,false},{2420,"Fox",3,17000.,false,false},
        {2110,"Fox",4,4100.,true,true},{2150,"Fox",4,4200.,false,false}},1,540);
    TestTrue(TEXT("A second distant family is possible without stacking three of a species"),
        Distant.Num()==4 && Distant.Contains(2950) && Distant.Contains(2110) &&
        Distant.Contains(2420) && !Distant.Contains(2150));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinRangeEdges,"AshFarm.Fauna.RangeEdges",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinRangeEdges::RunTest(const FString& Parameters)
{
    auto Selected=[](bool Live,double Range)
    {
        return Basin::SelectFamilies({{1,"Stag",4,Range,Live,false}},1,440).Contains(1);
    };
    TestTrue(TEXT("Arrives inside"),Selected(false,19000));
    TestFalse(TEXT("No new family in buffer"),Selected(false,19001));
    TestTrue(TEXT("Existing family stays in buffer"),Selected(true,23000));
    TestFalse(TEXT("Beyond departure radius"),Selected(true,23001));
    Basin::FBehaviour Deer,Bird;
    Deer.Species="Stag";
    Bird.Species="Kite";
    Basin::FSenses Seen;
    Seen.Minute=800;
    TestTrue(TEXT("Deer browse during daytime"),Deer.Decide(Seen,.05f,true,false)>0);
    Seen.Minute=1260;
    TestTrue(TEXT("Deer return after sunset"),Deer.Decide(Seen,.05f,false,false)<0);
    Seen.Minute=600;
    TestTrue(TEXT("Kite rides thermals"),Bird.Flying() && Bird.Air(Seen,.05f).Y>0);
    Seen.Minute=628;
    TestTrue(TEXT("Kite stoops"),Bird.Air(Seen,.05f).Y<0);
    Seen.bShadow=true;
    TestTrue(TEXT("Kite flees airborne predators"),Bird.Air(Seen,.05f).Y>0 && Bird.Action=="BreakAway");
    Basin::FBehaviour Fox;
    Fox.Species="Fox";
    Seen=Basin::FSenses{};
    Seen.bScoutWindow=true;
    TestTrue(TEXT("No prey, scout only"),Fox.Decide(Seen,.1f,true,false)>0 && Fox.Action=="Scout");
    Seen.bPreyOutside=true;
    TestTrue(TEXT("Pursuit supersedes scouting"),Fox.Decide(Seen,.1f,false,false)>0 && Fox.Action=="Trail");
    Seen.Hazard="Sandstorm";
    TestTrue(TEXT("Hazard cancels outing"),Fox.Decide(Seen,.1f,false,false)<0 && Fox.Action=="Retreat");
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinFlyover,"AshFarm.Fauna.Flyover",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinFlyover::RunTest(const FString& Parameters)
{
    const FVector Animal(12000,34000,-9500);
    const FVector Ground=Animal+FVector(125,0,96);
    const FVector Above=Animal+FVector(125,0,1800);
    const FVector Below=Animal+FVector(125,0,-600);
    TestEqual(TEXT("Nearby footsteps"),Basin::VisitorDistance(Animal,Ground,false),125.f);
    TestTrue(TEXT("No ground alarm from below a bridge"),Basin::VisitorDistance(Animal,Below,false)>2450.f);
    TestEqual(TEXT("Airborne predator keeps its horizontal reach"),Basin::VisitorDistance(Above,Ground,true),0.f);
    Basin::FSenses Seen;
    Basin::FBehaviour Maw;
    Maw.Species="Maw";
    Seen.Hazard="Radiation";
    Seen.VisitorRange=Basin::VisitorDistance(Animal,Above,false);
    TestTrue(TEXT("Flyover outside ground HUD and audio"),Seen.VisitorRange>3000.f);
    Maw.Patrol(Seen,.05f,100.f,500.f);
    TestTrue(TEXT("No ground challenge during flyover"),Maw.Action=="Enraged");
    Seen.VisitorRange=Basin::VisitorDistance(Animal,Ground,false);
    Maw.Patrol(Seen,.05f,100.f,500.f);
    TestTrue(TEXT("Landing still triggers warning"),Maw.Action=="Challenge");
    Seen.VisitorRange=Basin::VisitorDistance(Animal,Above,false);
    Maw.Patrol(Seen,.05f,100.f,500.f);
    TestTrue(TEXT("Takeoff cancels uncommitted rush"),Maw.Action=="Recover");
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinCityRanges,"AshFarm.Fauna.CityRanges",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinCityRanges::RunTest(const FString& Parameters)
{
    TSet<int32> Leaders;
    TMap<FName,int32> CityFamilies;
    for (const auto& Row:Basin::SurveyedRanges)
    {
        TestTrue(TEXT("Range is within the surveyed Main terrain"),
            Row.North>=-220000 && Row.North<=327000 && Row.East>=-180400 && Row.East<=199600);
        TestFalse(TEXT("Permanent family tag is unique"),Leaders.Contains(Row.Leader));
        Leaders.Add(Row.Leader);
        if (Row.Leader>=2010) ++CityFamilies.FindOrAdd(FName(Row.Kind));
    }
    for (int32 Leader=1010;Leader<=1500;Leader+=10)
        TestTrue(TEXT("Original basin tags retained"),Leaders.Contains(Leader));
    TestEqual(TEXT("All species use the extended map"),CityFamilies.Num(),20);
    for (const auto& Pair:CityFamilies)
        TestTrue(TEXT("Multiple city families per species"),Pair.Value>=2);
    for (const auto& City:Basin::CityCatalogue())
        TestEqual(TEXT("New species form multiple permanent colonies"),
            CityFamilies.FindRef(City.Kind),City.Airborne()?6:4);

    // Independent UE world positions (north/east, cm) for the causeway, three
    // parks, Downtown, Brooklyn Bridge, Harlem, Queens and both airport gates.
    const FVector2D Visits[] = {
        {-24200,4800}, {20000,21600}, {126000,-40800}, {180000,21600},
        {54000,-43200}, {50000,-21600}, {154000,-38400}, {94000,33600},
        {122000,52800}, {38000,67200}
    };
    for (const auto& Visit:Visits)
    {
        TArray<Basin::FCandidate> Pool;
        for (const auto& Row:Basin::SurveyedRanges)
        {
            if (Row.Leader<2010) continue;
            const double Range=(Visit-FVector2D(Row.North,Row.East)).Size();
            if (Range>Basin::ArrivalRadius) continue;
            const FName Species(Row.Kind);
            Pool.Add({Row.Leader,Species,Basin::FamilySize(Species,Row.Leader),Range,false,false});
        }
        for (int32 Minute=0;Minute<1440;Minute+=90)
        {
            const auto Selected=Basin::SelectFamilies(Pool,1,Minute);
            int32 Count=0,Monsters=0;
            for (const auto& C:Pool)
            {
                if (!Selected.Contains(C.Id)) continue;
                Count+=C.Size;
                Monsters+=C.Species=="Maw" || C.Species=="Veil";
            }
            TestTrue(TEXT("Fresh arrivals on the city route"),Count>0);
            TestTrue(TEXT("City respects shared population limits"),
                Count<=ABasinAnimal::PopulationLimit() && Selected.Num()<=Basin::MaxFamilies && Monsters<=1);
        }
    }
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBasinCityWildlife,"AshFarm.Fauna.CityWildlife",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBasinCityWildlife::RunTest(const FString& Parameters)
{
    TSet<FName> Names;
    for (const auto& Kind:Basin::CityCatalogue())
    {
        Names.Add(Kind.Kind);
        Basin::FBehaviour Adult,Young;
        Adult.Species=Young.Species=Kind.Kind;
        Basin::FSenses Seen;
        Seen.Minute=Kind.Wake;
        TestTrue(TEXT("Active at waking hour"),Basin::InSeason(Kind.Kind,Seen.Minute));
        TestFalse(TEXT("Inactive at sleeping hour"),Basin::InSeason(Kind.Kind,Kind.Sleep));
        TestFalse(TEXT("Wildlife never counts as a combat target"),Adult.Monster());
        TestEqual(TEXT("Flight and terrain assignments match"),Kind.Airborne(),Adult.Flying());
        if (Kind.Airborne())
        {
            Seen.bShadow=true;
            TestTrue(TEXT("Flock climbs out of danger"),Adult.Air(Seen,.1f).Y>0 && Adult.Action=="BreakAway");
            Seen.bShadow=false;
            Seen.Hazard="Sandstorm";
            TestTrue(TEXT("Climbs into wind"),Adult.Air(Seen,.1f).Y>0 && Adult.Action=="Windward");
            continue;
        }
        TestTrue(TEXT("Start foraging"),Adult.Decide(Seen,.1f,true,false)>0);
        TestTrue(TEXT("Juvenile follows the guide"),Young.Follow(Seen,.1f,0,500,.5f,Adult.Action,true,1.f)>0);
        Seen.bDisturbed=true;
        const bool Defend=Kind.Kind=="Porcupine" || Kind.Kind=="Tortoise";
        const float Escape=Adult.Decide(Seen,.1f,false,false);
        TestTrue(TEXT("Brace or run"),Defend?Escape==0.f:Escape<0.f);
        Seen.Hazard="AcidRain";
        TestTrue(TEXT("Rain overrides defense"),Adult.Decide(Seen,.1f,false,false)<0.f && Adult.Action=="Retreat");
        TestTrue(TEXT("Young seek shelter"),Young.Follow(Seen,.1f,150,500,.5f,Adult.Action,true,1.f)<0.f);
    }
    TestEqual(TEXT("Ten distinct city species"),Names.Num(),10);
    return true;
}
#endif
