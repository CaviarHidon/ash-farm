#if WITH_DEV_AUTOMATION_TESTS

#include "Misc/AutomationTest.h"
#include "../CityStreets.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FCityInfectedRoads, "AshFarm.Infected.StreetSelection",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FCityInfectedRoads::RunTest(const FString& Parameters)
{
    using namespace InfectedStreets;
    TestTrue(TEXT("Downtown crossing"), Street(FVector(58000,-52800,0)));
    TestTrue(TEXT("Midtown road"), Street(FVector(101000,-38400,0)));
    TestFalse(TEXT("Interior of large park"), Street(FVector(122000,-43200,0)));
    TestFalse(TEXT("Farm perimeter protected"), Street(FVector(6000,4800,0)));
    TestFalse(TEXT("Brooklyn yard protected"), City(FVector(-6100,-2100,95)));
    TestFalse(TEXT("Jetpack altitude"), City(FVector(58000,-52800,520)));
    TestFalse(TEXT("Basin"), City(FVector(-73000,21000,-10500)));
    TestFalse(TEXT("Unpaved river crossing"), Street(FVector(50000,-20900,0)));
    TestFalse(TEXT("Highway beyond the map"), Street(FVector(260000,-62400,0)));
    TestTrue(TEXT("North lane lateral offset"), Snap(FVector(58234,-52807,100),true,117).Equals(FVector(58234,-52683,0)));
    TestTrue(TEXT("East lane lateral offset"), Snap(FVector(58111,-52529,100),false,-88).Equals(FVector(57912,-52529,0)));
    int32 Count=0;
    for (int32 N=-14;N<=43;++N)
        for (int32 E=0;E<32;++E)
        {
            if (Mask(E,N,&FRow::East)) ++Count;
            if (Mask(E,N,&FRow::North)) ++Count;
        }
    TestEqual(TEXT("All retained links from ny_lanes"),Count,1653);
    TestTrue(TEXT("Brooklyn curved roadway"),Street(FVector(10535,35635,0)));
    TestFalse(TEXT("Old alignment now off the bend"),Street(FVector(10000,36000,0)));
    TestFalse(TEXT("Former road through merged yards"),Street(FVector(8000,43200,0)));
    const FVector Bend(10535,35635,0);
    TestTrue(TEXT("Snap follows the curve"),Snap(Bend,false,0).Equals(Bend));
    TestTrue(TEXT("Offset follows lane normal"),Street(Snap(Bend,false,215)));
    TestEqual(TEXT("Ground floor inventory after ruin removal"),int32(UE_ARRAY_COUNT(Doors)),805);
    TestEqual(TEXT("Farm never resolves an entrance"),FindDoor(FVector(0,0,96)),INDEX_NONE);
    TestEqual(TEXT("Demolished tower at (2, 7) has no entrance"),FindDoor(FVector(67700,-50400,110)),INDEX_NONE);
    const FVector Aisle(71700,-50400,110);
    const int32 Entry=FindDoor(Aisle);
    if (!TestTrue(TEXT("Downtown room has a route"),Entry!=INDEX_NONE)) return false;
    const auto& Door=Doors[Entry];
    TestTrue(TEXT("Downtown tower at (2, 8) threshold"),Door.Centre().Equals(FVector(70900,-50400,14)));
    TestFalse(TEXT("Interior remains outside the spawn mask"),Street(Aisle-FVector(0,0,96)));
    const FVector Lane(70200,-51200,2);
    const FVector Landing=Door.Waypoint(Lane,Aisle,true);
    TestTrue(TEXT("Turn outside before entering"),Landing.Equals(FVector(70688,-50400,14)));
    TestTrue(TEXT("Cross inside at centre"),Door.Waypoint(Landing,Aisle,true).Equals(FVector(71045,-50400,14)));
    TestTrue(TEXT("Exit via same opening"),Door.Waypoint(Aisle,Lane,false).Equals(FVector(71048,-50400,14)));
    const int32 Rotated=FindDoor(FVector(25289,12145,110));
    if (!TestTrue(TEXT("Angled residential doorway"),Rotated!=INDEX_NONE)) return false;
    const auto& Home=Doors[Rotated];
    TestTrue(TEXT("Aisle faces southwest"),Home.Inward().Equals(FVector(-.9437,-.3309,0),.001));
    const FVector Porch=Home.Centre()-Home.Inward()*Home.Approach;
    TestTrue(TEXT("Entry on the rotated centreline"),Home.Waypoint(Porch,Home.Centre(),true)
        .Equals(Home.Centre()+Home.Inward()*145.));
    for (int32 I=0;I<int32(UE_ARRAY_COUNT(Doors));++I)
    {
        const auto& D=Doors[I];
        if (I && D.North<Doors[I-1].North) { AddError(TEXT("Door lookup requires sorted rows")); return false; }
        const FVector Inside=D.Centre()+D.Inward()*153.;
        if (FindDoor(Inside)!=(Protected(Inside) ? INDEX_NONE : I))
        {
            AddError(FString::Printf(TEXT("Mismatched portal at %d, %d"),D.North,D.East));
            return false;
        }
    }
    return true;
}

#endif
