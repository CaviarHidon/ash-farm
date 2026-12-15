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
                Near+=C.Range<4500.;
                Monsters+=C.Species=="Maw" || C.Species=="Veil";
            }
            Coexists|=Group.Contains(3) && Group.Contains(5);
            TestTrue(TEXT("Never splits a protected family"),Group.Contains(1));
            TestTrue(TEXT("Total and local budgets"),Count<=18 && Group.Num()<=5 && Near<=3 && Monsters<=1);
            TestTrue(TEXT("No pressure to fill all slots"),Count<=Basin::TargetSize((Day-1)*16+Minute/90));
            TestTrue(TEXT("Stable within one window"),Group==Basin::SelectFamilies(Pool,Day,Minute+89));
        }
    }
    TestTrue(TEXT("Changing family line-up"),Seen.Num()>=8);
    TestTrue(TEXT("Rodents and foxes can interact"),Coexists);
    const auto Held=Basin::SelectFamilies({{1,"Ram",4,1000.,true,true},
        {7,"Crane",6,2500.,true,true},{9,"Moth",7,1700.,true,true},{11,"Maw",4,5000.,false,false}},1,360);
    TestTrue(TEXT("Nearby families may exceed target but never hard cap"),
        Held.Num()==3 && Held.Contains(1) && Held.Contains(7) && Held.Contains(9));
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
    TestTrue(TEXT("Arrives inside"),Selected(false,13000));
    TestFalse(TEXT("No new family in buffer"),Selected(false,14500));
    TestTrue(TEXT("Existing family stays in buffer"),Selected(true,14500));
    TestFalse(TEXT("Beyond departure radius"),Selected(true,16501));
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
#endif
