# Ash Farm

基于 Unreal Engine 5.8 的单机模拟经营项目。已完成 M01 种植床与土壤、M02 手压井与供水。M02 验收通过，可以进入 M03。

[M02 验收记录](M02_验收记录.md)

## 打开项目

使用 Unreal Engine 5.8 打开 `AshFarm.uproject`。编辑器和游戏的默认地图为 `/Game/0_/Maps/Main`；首次打开需要构建 `AshFarmEditor` C++ 模块。

## M01：种植床与土壤

- `APlantBed`：床位编号、土壤肥力/水分/温度、辐射/毒素参数，可在 Details 面板逐实例调整。
- 土壤品质按肥力分为贫瘠、普通、肥沃；对应生长演示倍率分别为 0.5、1.0、1.5。`SetSoilFertility` 会限制输入范围并刷新品质。
- 每块床包含碰撞盒和种植点，外观使用 PolygonFarm 的 `SM_Prop_PlantBox_Large_01`。在床位 0 启用了可观察的生长进度演示；真正的作物生命周期留给后续模块。
- `Main` 地图有六块独立编号的种植床；地面已扩展以容纳全部床位。

## 验证

在 UE 编辑器中打开 `Main`，检查 `PlantBed_M01_00` 至 `PlantBed_M01_05` 的参数，然后运行 PIE。已使用 UE 5.8 构建 `AshFarmEditor`，并通过地图重新加载、品质/倍率边界测试及六块床 `BeginPlay` 的运行日志检查。

## 素材

`Content/PolygonFarm` 是项目使用的第三方美术素材。仓库应保持私有，并由仓库维护者确认对素材的使用与分发权限。
