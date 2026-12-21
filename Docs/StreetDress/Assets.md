# 灰烬农场 · 街区成品资产登记

本次从 23 个来源模型或套件中选取 33 件网格。表中名称可直接打开原始资产页，项目名对应 `Content/0_/Streetworks` 下的静态网格，省略统一前缀 `SM_`。

采用的模型及随附贴图均按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.zh-hans) 发布，可修改、商用并随项目分发，无需署名。Tevy 在各模型页标明许可，另两家分别见 [Poly Haven 资产许可](https://polyhaven.com/license) 与 [Grab3D 许可](https://grab3d.com/license/)。登记范围仅含下载的模型及配套贴图。

## Tevy · 干谷建筑与屋顶水塔

采用 LOD0 整件网格，合并部件并关闭原有灯牌与窗户自发光。街屋布置在干谷与旧货场，水塔单独安放在已有屋顶。

| 来源模型 | 版本 | 项目名 | 采用部分 |
| --- | --- | --- | --- |
| [Apartment Block](https://tevy.dev/models/apartment-block) | v2 | `TradeBlockFlat` | 六层公寓、底商与阳台 |
| [Corner Shop Block](https://tevy.dev/models/corner-shop-block) | v2 | `TradeBlockShop` | 转角铺面、条纹雨棚与楼上住宅 |
| [Mixed Tenant Block](https://tevy.dev/models/mixed-tenant-block) | v1 | `TradeBlockTenant` | 商办楼、招牌箱与屋顶广告架 |
| [Ruined Apartment Shell](https://tevy.dev/models/ruined-apartment-shell) | v2 | `TradeBlockRuin` | 坍塌楼板、外露钢筋与瓦砾 |
| [Abandoned Fuel Station](https://tevy.dev/models/abandoned-fuel-station) | v2 | `TradeBlockFuel` | 破损顶棚、加油机与值班亭 |
| [Scrap Shanty](https://tevy.dev/models/scrap-shanty) | v1 | `TradeBlockShack` | 拼板棚屋，保留关门状态 |
| [Rooftop Water Tower](https://tevy.dev/models/roof-water-tower) | v2 | `TradeBlockTower` | 木制储水桶、钢架与爬梯 |

## Poly Haven · 街屋立面与市政设施

立面采用 2K 套件中的 11 个构件，按原有开间和层高布置，保留原有门洞、窗格和破损处。下表列出 `TradeFacade` 后的构件名称。

| 来源套件 | 采用部位 | 构件名称 |
| --- | --- | --- |
| [Modular Urban Apartments Facade](https://polyhaven.com/a/modular_urban_apartments_facade) | 齿形檐口、柱头、壁柱、柱脚、石材勒脚 | `Dentils`、`Capital`、`Flute`、`Plinth`、`Stone` |
| [Modular Factory Facade](https://polyhaven.com/a/modular_factory_facade) | 压顶、檐角柱头、砖墩、腰线、窗楣、柱脚 | `Coping`、`Keystone`、`Brick`、`Belt`、`Lintel`、`Foot` |

街具和设备采用 1K 版本。部分模型提供多种新旧状态，表中列明所选版本。

| 来源模型 | 项目名 | 用途 |
| --- | --- | --- |
| [Fire Hydrant](https://polyhaven.com/a/fire_hydrant) | `TradeFixtureHydrant` | 街边消防栓，选旧化款 |
| [Water Manhole Cover](https://polyhaven.com/a/water_manhole_cover) | `TradeFixtureWater` | 取代部分路面井盖，保留电力井盖 |
| [Utility Box 01](https://polyhaven.com/a/utility_box_01) | `TradeFixtureCabinet` | 路口信号控制柜和街边机柜 |
| [Utility Box 02](https://polyhaven.com/a/utility_box_02) | `TradeFixtureUtility` | 车站、医院等路段的公用设备箱 |
| [Metal Trash Can](https://polyhaven.com/a/metal_trash_can) | `TradeFixtureDustbin` | 人行道垃圾桶，选锈蚀款 |
| [Painted Wooden Bench](https://polyhaven.com/a/painted_wooden_bench) | `TradeFixtureBench` | 街边及公园长椅 |
| [Concrete Road Barrier 02](https://polyhaven.com/a/concrete_road_barrier_02) | `TradeFixtureBarrier` | 农庄南门两端及沿街混凝土路障 |
| [Exterior Aircon Unit](https://polyhaven.com/a/exterior_aircon_unit) | `TradeFixtureCompressor` | 楼梯间背墙及公共建筑空调外机，选锈蚀款 |
| [Power Box 01](https://polyhaven.com/a/power_box_01) | `TradeFixtureBreaker` | 楼梯间背墙配电箱 |
| [Barrel_01](https://polyhaven.com/a/Barrel_01) | `TradeFixtureDrum` | 货场与街边金属桶 |
| [Hand Truck](https://polyhaven.com/a/hand_truck) | `TradeFixtureDolly` | 仓场、市场与农庄周边的手推货车 |

## Grab3D · 道路与铺装

从 [Urban Street Kit](https://grab3d.com/kits/urban-street/) 的 3 组模型中拆出 4 件。车道只取沥青面层及其贴图，沿用原路面碰撞、标线、风沙与修补痕迹。

| 来源模型 | 项目名 | 采用部分 |
| --- | --- | --- |
| [Road Segment](https://grab3d.com/models/city/road-segment/) | `TradeRoadDeck` | 直段与路口衔接处的沥青面层 |
| [Road Segment](https://grab3d.com/models/city/road-segment/) | `TradeRoadWalk` | 单侧 5 米花岗岩边石与混凝土铺砖，避开坡口和排水沟 |
| [Four-Way Intersection](https://grab3d.com/models/city/road-intersection-4way/) | `TradeRoadCross` | 四向交叉口的弧边面层 |
| [T-Junction](https://grab3d.com/models/city/road-t-junction/) | `TradeRoadTee` | 丁字路口面层，按支路方向旋转 |

## 道路候选筛选记录

以下 Grab3D 模型已下载检查，未纳入项目。

| 候选 | 暂缓原因 |
| --- | --- |
| [弯道](https://grab3d.com/models/city/road-curve-90/)、[环岛](https://grab3d.com/models/city/roundabout/) | 固定直角弯和环岛无法贴合现有住宅区连续变向的道路中心线。 |
| [斑马线](https://grab3d.com/models/city/road-crosswalk/)、[路缘坡道](https://grab3d.com/models/city/curb-ramp-segment/) | 原有过街线、提示板和碰撞坡面共用定位点。候选坡道高约 16 厘米，超过现有人行道的 10.6 厘米。 |
| [高速路段](https://grab3d.com/models/city/highway-segment/)、[防撞护栏](https://grab3d.com/models/city/guard-rail/) | 高速路模块宽 23.6 米，04 引道仅宽 11 米。引道已有沿坡铺设的护栏和引导灯。 |
| [雨水口](https://grab3d.com/models/city/storm-drain/) | 候选为 0.5 米见方的独立雨水口，现有双格栅与侧向进水口共用约 1.25 米宽的井框。 |
