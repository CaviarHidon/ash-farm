const results = {
  "engine": "5.8.4-58902052+++UE5+Release-5.8",
  "assets": {
    "models": 560,
    "instances": 131336,
    "batches": 596,
    "layers": {
      "city_gridworks": 816,
      "city_airside": 293,
      "city_crossings": 6507,
      "city_boroughs": 1635,
      "city_ballparks": 814,
      "city_streetlife": 260,
      "city_causeway": 631,
      "city_municipal": 1098,
      "city_marketworks": 1401,
      "city_pavement": 74945,
      "city_roofing": 4044,
      "city_apronworks": 192,
      "city_houseworks": 11704,
      "city_lamps": 3373,
      "city_officeworks": 439,
      "city_overhead": 687,
      "city_parks": 778,
      "city_publicwalls": 2096,
      "city_railworks": 12897,
      "city_enclosure": 218,
      "city_farmstead": 94,
      "city_reserve": 103,
      "city_glasshouse": 194,
      "city_roadwork": 200,
      "city_highways": 936,
      "city_furniture": 396,
      "city_storefronts": 1201,
      "city_skyline": 241,
      "city_stationworks": 274,
      "city_viaduct": 2869
    },
    "extraPanes": 327,
    "materialSlots": {
      "meshes": 609,
      "sections": 4612,
      "changed": [],
      "failed": []
    },
    "content": {
      "Content/0_/Glazing/Windows.bin": "b3f46d65604c660ad6a01fcdddfa60d974f93ab16d224926e8e6166be12afd55",
      "Content/0_/Streetworks/Districts.bin": "b2ef21b363b0e0c15cf657475c025a275c69a6218bd56228bb97635d6779ddc6",
      "ArtSource/Greyline/Streetworks/streetworks.json": "a0250958a8e6bb3fcecb5f36f966b38910d6c0e4d0ecdbea9678590795733c05"
    }
  },
  "grades": {
    "samples": 1464,
    "ramps": 488,
    "errors": []
  },
  "audit": {
    "passed": true,
    "modules": [
      "city_pavement",
      "city_municipal",
      "city_crossings",
      "city_railworks",
      "city_stationworks",
      "city_houseworks",
      "city_marketworks",
      "city_gridworks",
      "city_skyline",
      "city_causeway",
      "city_reserve",
      "city_farmstead",
      "city_lamps",
      "city_airside",
      "city_boroughs",
      "city_furniture",
      "city_ballparks",
      "city_officeworks",
      "city_highways",
      "city_parks",
      "city_enclosure",
      "city_storefronts",
      "city_overhead",
      "city_streetlife",
      "city_publicwalls",
      "city_apronworks",
      "city_roadwork",
      "city_glasshouse",
      "city_roofing",
      "city_viaduct"
    ],
    "models": 560,
    "checks": {
      "instances": 131336,
      "segment_pairs": 5211,
      "opening_pairs": 1963,
      "instances_after_pruning": 4453,
      "street_panes": 327,
      "street_pane_suspects": 0
    },
    "routes": {
      "groups": {
        "entrances": {
          "total": 1197,
          "passed": 1197,
          "variants": 1197,
          "viable_before": 1197,
          "viable_after": 1197
        },
        "residential_approaches": {
          "total": 1044,
          "passed": 1044,
          "variants": 5189,
          "viable_before": 5067,
          "viable_after": 5067
        },
        "streets": {
          "total": 1653,
          "passed": 1653,
          "variants": 1653,
          "viable_before": 1653,
          "viable_after": 1653
        },
        "bridges": {
          "total": 10,
          "passed": 10,
          "variants": 10,
          "viable_before": 10,
          "viable_after": 10
        },
        "avenues": {
          "total": 1,
          "passed": 1,
          "variants": 1,
          "viable_before": 1,
          "viable_after": 1
        },
        "approach": {
          "total": 1,
          "passed": 1,
          "variants": 1,
          "viable_before": 1,
          "viable_after": 1
        },
        "tunnels": {
          "total": 2,
          "passed": 2,
          "variants": 2,
          "viable_before": 2,
          "viable_after": 2
        },
        "platforms": {
          "total": 68,
          "passed": 68,
          "variants": 68,
          "viable_before": 68,
          "viable_after": 68
        },
        "frontages": {
          "total": 170,
          "passed": 170,
          "variants": 1144,
          "viable_before": 1011,
          "viable_after": 1011
        },
        "park_walks": {
          "total": 132,
          "passed": 132,
          "variants": 924,
          "viable_before": 877,
          "viable_after": 877
        }
      },
      "total": 4278,
      "passed": 4278,
      "mandatory": [],
      "optional": [],
      "baseline_failures": []
    },
    "glass": {
      "panes": 352316,
      "by_kind": {
        "0": 351171,
        "1": 383,
        "4": 738,
        "5": 24
      },
      "suspects": []
    },
    "coordinates": "ny_plan metres, UE centimetres. Indices are zero-based.",
    "method": "Packed Streetworks transforms, source faces, frameless panes, continuous ny_clearance sweeps. Only viable base alternatives count. Optional routes retain another clear path.",
    "limits": "Visual intersections before text baking. Streetworks has no Pawn collision. Glass flags are advisory for world-space Windows.bin panes before breakage. Pane-to-own-frame, warehouse components and runtime farm windows are excluded."
  },
  "expedition": {
    "paths": 120,
    "sweeps": 58213,
    "doors": {
      "total": 1197,
      "passed": 1197,
      "sweeps": 105008,
      "issues": {}
    }
  },
  "walk": {
    "Farmstead": 61,
    "Classic": 61
  },
  "walkDetail": {
    "Farmstead": {
      "goals": 526,
      "routes": {
        "NY_FarmSouth": 6,
        "NY_FarmWestViaSouth": 8,
        "NY_FarmNorthViaSouth": 10,
        "NY_FarmToQViaSouth": 17,
        "NY_Lanes_Brooklyn": 36,
        "NY_Lanes_Queens": 48,
        "NY_Lanes_Harlem": 36,
        "NY_Lanes_Bronx": 48,
        "RefractionGate": 15,
        "Ark": 34,
        "Crater": 9,
        "Starport": 34,
        "NY_Approach": 4,
        "Station_Q_SOUTH_YARD": 5,
        "NY_Brooklyn": 1,
        "NY_MacombsDam": 1,
        "NY_Tunnel_QueensMidtown": 5,
        "BridgeWest": 6,
        "BridgeEast": 5,
        "GrainLiftRoom": 6,
        "GrainBin01": 6,
        "GrainBin02": 6,
        "GrainBin03": 6,
        "Interior_empire": 4,
        "Interior_chrysler": 4,
        "Interior_wtc": 4,
        "Interior_flatiron": 4,
        "Interior_times": 4,
        "Interior_hospital": 4,
        "Interior_theatre": 4,
        "Interior_airport": 4,
        "Interior_quarantine": 4,
        "Interior_station": 4,
        "Interior_school": 4,
        "Interior_power": 4,
        "Interior_police": 4,
        "Interior_shelter": 4,
        "Interior_water": 4,
        "Interior_waste": 4,
        "Interior_cityhall": 4,
        "Interior_market": 4,
        "Interior_depot": 4,
        "Interior_repairs": 4,
        "Interior_control_tower": 4,
        "Interior_camp": 4,
        "Interior_stadium": 4,
        "Interior_fire": 4,
        "Interior_house_4": 4,
        "Interior_tower_8": 4,
        "Interior_tenement_2": 4,
        "Interior_lookout": 26,
        "Interior_row_0": 4,
        "Interior_row_1": 4,
        "Interior_row_2": 4,
        "Interior_row_3": 4,
        "Interior_row_4": 4,
        "Interior_row_5": 4,
        "Interior_row_6": 4,
        "Interior_row_7": 4,
        "Interior_row_8": 4,
        "Interior_row_9": 4
      }
    },
    "ClassicFarm": {
      "goals": 518,
      "routes": {
        "NY_FarmSouth": 6,
        "NY_FarmNorth": 8,
        "NY_FarmWest": 4,
        "NY_FarmToQ": 15,
        "NY_Lanes_Brooklyn": 36,
        "NY_Lanes_Queens": 48,
        "NY_Lanes_Harlem": 36,
        "NY_Lanes_Bronx": 48,
        "RefractionGate": 15,
        "Ark": 34,
        "Crater": 9,
        "Starport": 34,
        "NY_Approach": 4,
        "Station_Q_SOUTH_YARD": 5,
        "NY_Brooklyn": 1,
        "NY_MacombsDam": 1,
        "NY_Tunnel_QueensMidtown": 5,
        "BridgeWest": 6,
        "BridgeEast": 5,
        "GrainLiftRoom": 6,
        "GrainBin01": 6,
        "GrainBin02": 6,
        "GrainBin03": 6,
        "Interior_empire": 4,
        "Interior_chrysler": 4,
        "Interior_wtc": 4,
        "Interior_flatiron": 4,
        "Interior_times": 4,
        "Interior_hospital": 4,
        "Interior_theatre": 4,
        "Interior_airport": 4,
        "Interior_quarantine": 4,
        "Interior_station": 4,
        "Interior_school": 4,
        "Interior_power": 4,
        "Interior_police": 4,
        "Interior_shelter": 4,
        "Interior_water": 4,
        "Interior_waste": 4,
        "Interior_cityhall": 4,
        "Interior_market": 4,
        "Interior_depot": 4,
        "Interior_repairs": 4,
        "Interior_control_tower": 4,
        "Interior_camp": 4,
        "Interior_stadium": 4,
        "Interior_fire": 4,
        "Interior_house_4": 4,
        "Interior_tower_8": 4,
        "Interior_tenement_2": 4,
        "Interior_lookout": 26,
        "Interior_row_0": 4,
        "Interior_row_1": 4,
        "Interior_row_2": 4,
        "Interior_row_3": 4,
        "Interior_row_4": 4,
        "Interior_row_5": 4,
        "Interior_row_6": 4,
        "Interior_row_7": 4,
        "Interior_row_8": 4,
        "Interior_row_9": 4
      }
    }
  },
  "suites": [
    {
      "name": "街景与坡口",
      "case": "Scenes",
      "checks": 6,
      "photos": 94,
      "result": "PASS"
    },
    {
      "name": "入夜",
      "case": "Night",
      "checks": 6,
      "photos": 22,
      "result": "PASS"
    },
    {
      "name": "落日",
      "case": "Sunset",
      "checks": 6,
      "photos": 22,
      "result": "PASS"
    },
    {
      "name": "巡览、近看与时段切换（模拟键位）",
      "case": "Tour",
      "checks": 115,
      "photos": 41,
      "result": "PASS"
    },
    {
      "name": "全高清街景",
      "case": "FullHD",
      "checks": 24,
      "photos": 18,
      "result": "PASS"
    },
    {
      "name": "原视口拍摄复测",
      "case": "Standard",
      "checks": 6,
      "photos": 2,
      "result": "PASS"
    },
    {
      "name": "经典农场与坡口",
      "case": "Classic",
      "checks": 6,
      "photos": 8,
      "result": "PASS"
    },
    {
      "name": "实体窗格与候车亭",
      "case": "Glazing",
      "checks": 118,
      "photos": 32,
      "result": "PASS"
    },
    {
      "name": "纽约四区、日夜与天气",
      "case": "City",
      "checks": 36,
      "photos": 124,
      "result": "PASS"
    },
    {
      "name": "帧间隔",
      "case": "Perf",
      "checks": 2,
      "photos": 0,
      "result": "PASS"
    },
    {
      "name": "新版农庄",
      "case": "Farmstead",
      "checks": 20,
      "photos": 20,
      "result": "PASS"
    },
    {
      "name": "室内往返",
      "case": "Interiors",
      "checks": 21,
      "photos": 18,
      "result": "PASS"
    },
    {
      "name": "住所",
      "case": "Lodge",
      "checks": 2,
      "photos": 7,
      "result": "PASS"
    },
    {
      "name": "遗种研究室",
      "case": "SeedLab",
      "checks": 49,
      "photos": 10,
      "result": "PASS"
    },
    {
      "name": "采收、建造与预警",
      "case": "FarmWork",
      "checks": 37,
      "photos": 1,
      "result": "PASS"
    },
    {
      "name": "避难屋建造",
      "case": "Shelter",
      "checks": 12,
      "photos": 1,
      "result": "PASS"
    },
    {
      "name": "运输车",
      "case": "Rover",
      "checks": 70,
      "photos": 8,
      "result": "PASS"
    },
    {
      "name": "动物",
      "case": "Fauna",
      "checks": 178,
      "photos": 16,
      "result": "PASS"
    },
    {
      "name": "旧盆地",
      "case": "Caldera",
      "checks": 213,
      "photos": 75,
      "result": "PASS"
    }
  ],
  "performance": {
    "engine": "5.8.4-58902052+++UE5+Release-5.8",
    "checks": [
      {
        "check": "street instances",
        "actual": true,
        "expected": true
      },
      {
        "check": "first person",
        "actual": true,
        "expected": true
      }
    ],
    "screenshots": [],
    "lighting": {},
    "instances": 131336,
    "max_fps": 0.0,
    "tracks": {
      "farm": {
        "off": {
          "frames": 360,
          "mean_ms": 16.66,
          "median_ms": 16.7,
          "p95_ms": 18.22,
          "p99_ms": 18.89,
          "max_ms": 19.08,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.66,
          "median_ms": 16.64,
          "p95_ms": 18.41,
          "p99_ms": 19.28,
          "max_ms": 21.67,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "south_yard": {
        "off": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.64,
          "p95_ms": 17.67,
          "p99_ms": 18.04,
          "max_ms": 19.3,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.65,
          "p95_ms": 17.99,
          "p99_ms": 18.93,
          "max_ms": 23.48,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "sidewalk": {
        "off": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.67,
          "p95_ms": 18.16,
          "p99_ms": 20.04,
          "max_ms": 21.03,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.66,
          "median_ms": 16.69,
          "p95_ms": 17.77,
          "p99_ms": 18.82,
          "max_ms": 20.57,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "train": {
        "off": {
          "frames": 360,
          "mean_ms": 16.73,
          "median_ms": 16.6,
          "p95_ms": 17.78,
          "p99_ms": 19.77,
          "max_ms": 45.95,
          "over_33ms": 1,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.64,
          "p95_ms": 17.71,
          "p99_ms": 18.35,
          "max_ms": 19.03,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "bridge": {
        "off": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.65,
          "p95_ms": 17.63,
          "p99_ms": 18.65,
          "max_ms": 21.46,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.66,
          "p95_ms": 17.95,
          "p99_ms": 19.05,
          "max_ms": 19.53,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "tunnel": {
        "off": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.63,
          "p95_ms": 17.36,
          "p99_ms": 18.0,
          "max_ms": 18.37,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.63,
          "p95_ms": 17.82,
          "p99_ms": 18.93,
          "max_ms": 20.57,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "midtown": {
        "off": {
          "frames": 360,
          "mean_ms": 16.71,
          "median_ms": 16.65,
          "p95_ms": 17.77,
          "p99_ms": 18.96,
          "max_ms": 40.69,
          "over_33ms": 1,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.65,
          "p95_ms": 18.37,
          "p99_ms": 19.35,
          "max_ms": 20.02,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "queens": {
        "off": {
          "frames": 360,
          "mean_ms": 16.75,
          "median_ms": 16.67,
          "p95_ms": 17.6,
          "p99_ms": 19.27,
          "max_ms": 55.71,
          "over_33ms": 1,
          "over_50ms": 1
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.64,
          "p95_ms": 17.76,
          "p99_ms": 18.83,
          "max_ms": 19.41,
          "over_33ms": 0,
          "over_50ms": 0
        }
      },
      "bronx": {
        "off": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.67,
          "p95_ms": 17.44,
          "p99_ms": 18.18,
          "max_ms": 21.02,
          "over_33ms": 0,
          "over_50ms": 0
        },
        "on": {
          "frames": 360,
          "mean_ms": 16.67,
          "median_ms": 16.68,
          "p95_ms": 17.49,
          "p99_ms": 18.32,
          "max_ms": 19.61,
          "over_33ms": 0,
          "over_50ms": 0
        }
      }
    },
    "order": [
      "off",
      "on",
      "on",
      "off"
    ],
    "outliers_ms": [
      [
        "train",
        "off",
        31,
        45.95
      ],
      [
        "midtown",
        "off",
        102,
        40.69
      ],
      [
        "queens",
        "off",
        45,
        55.71
      ]
    ],
    "total": {
      "off": {
        "frames": 3240,
        "mean_ms": 16.69,
        "median_ms": 16.65,
        "p95_ms": 17.77,
        "p99_ms": 18.95,
        "max_ms": 55.71,
        "over_33ms": 3,
        "over_50ms": 1
      },
      "on": {
        "frames": 3240,
        "mean_ms": 16.67,
        "median_ms": 16.66,
        "p95_ms": 18.0,
        "p99_ms": 18.93,
        "max_ms": 23.48,
        "over_33ms": 0,
        "over_50ms": 0
      }
    },
    "result": "PASS"
  },
  "workshop": [
    [
      215,
      -3030,
      97
    ],
    [
      -2049,
      -3030,
      97
    ]
  ],
  "warehouseDock": [
    600,
    -1160,
    0
  ],
  "automation": [
    "AshFarm.Camera.FirstPersonRoundTrip",
    "AshFarm.Fauna.ActivityWindows",
    "AshFarm.Fauna.AlarmCooldown",
    "AshFarm.Fauna.ArmadilloDig",
    "AshFarm.Fauna.ArmadilloTuck",
    "AshFarm.Fauna.CityRanges",
    "AshFarm.Fauna.ClanAlarm",
    "AshFarm.Fauna.ClanFoxDen",
    "AshFarm.Fauna.ClanGrowth",
    "AshFarm.Fauna.ClanMawDefense",
    "AshFarm.Fauna.ClanSharing",
    "AshFarm.Fauna.CraneAndMoth",
    "AshFarm.Fauna.Flyover",
    "AshFarm.Fauna.FoxTrail",
    "AshFarm.Fauna.HazardPriority",
    "AshFarm.Fauna.MawCommitment",
    "AshFarm.Fauna.MawPatrol",
    "AshFarm.Fauna.PatchRenewal",
    "AshFarm.Fauna.RangeBudget",
    "AshFarm.Fauna.RangeEdges",
    "AshFarm.Fauna.SeedCache",
    "AshFarm.Fauna.VeilFlight",
    "AshFarm.Fauna.WildDensity",
    "AshFarm.Homestead.ReserveBays",
    "AshFarm.M03.BedHarvestAndReplant",
    "AshFarm.M03.Configuration",
    "AshFarm.M03.EnvironmentAndLifecycle",
    "AshFarm.M03.M02WaterRegression",
    "AshFarm.M04.GreylineStockDisplay",
    "AshFarm.M04.InventoryCapacityAndQueries",
    "AshFarm.M04.PlantConsumeAndWarehouseHarvest",
    "AshFarm.M05.SelectSwitchAndDestroy",
    "AshFarm.M06.BuildAndUpgrade",
    "AshFarm.M06.GreylineInteractionAndBuilding",
    "AshFarm.M07.BedSelectionTrace",
    "AshFarm.M07.CropMaturityLifecycle",
    "AshFarm.M07.ExactTagRouting",
    "AshFarm.M07.InventoryConstructionEvents",
    "AshFarm.M07.PumpStateTransitions",
    "AshFarm.M07.SubscriberLifecycle",
    "AshFarm.M11.DailyStock",
    "AshFarm.M11.HarvestSellBuyReplant",
    "AshFarm.M11.RejectedTransactions",
    "AshFarm.M12.GreenhouseAndShelter",
    "AshFarm.M12.PumpRepair",
    "AshFarm.M12.ScheduleAndEvents",
    "AshFarm.Rover.RoundTrip",
    "AshFarm.Travel.JetpackRoundTrip"
  ],
  "builds": [
    "AshFarmEditor Win64 Development",
    "AshFarm Win64 Development"
  ],
  "stagedDependencies": [
    "$(ProjectDir)/Content/0_/Glazing/Windows.bin",
    "$(ProjectDir)/Content/0_/Streetworks/Districts.bin"
  ],
  "glass": {
    "world": 352316,
    "farm": 810,
    "warehouse": 59,
    "shelters": 327
  },
  "classicInstances": 130639,
  "assemblyMs": [
    3069.0,
    53.6,
    47.5,
    45.9,
    47.6,
    47.1,
    55.2,
    47.9
  ]
};
