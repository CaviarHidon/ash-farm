# Ash Farm

**协作前请先读 [项目视觉规范与实机检查方法](agent.md)。** 使用 AI 工具时，请从仓库根目录打开项目。若工具不支持仓库指令，请将 `agent.md` 加入会话上下文。

基于 Unreal Engine 5.8 的单机模拟经营项目。灰线种子保全站已接入 M05 的选中和交互功能。种植、收获、M06 建造和温室升级共用农场库存，登记台和货架随库存变化。团队验收版本为 UE 5.8.4。

[M02 验收记录](M02_验收记录.md)

[日晷小屋、周转仓与第一人称](Docs/Homestead/README.md) · [第一人称启动](查看生活区.cmd)

[M03 验收记录](M03_验收记录.md) · [M03 操作与交接说明](M03_交接说明.md)

[M04 仓库逻辑、建模接入与验收步骤](M04_仓库接入.md)

[M05 输入与交互接入和验收](M05_交互接入.md)

[M06 设施组件与建造接入和验收](M06_交接说明.md)

[M07 消息订阅、农场提示与库存预警](M07_交接说明.md)

[M08 灰线终端](M08_交接说明.md) · [验收记录](M08_验收记录.md)

[M09 时间与游戏规则](M09_交接说明.md) · [验收记录](M09_验收记录.md)

[M10 农业组派工](M10_交接说明.md) · [验收记录](M10_验收记录.md)

[M11 灰线交易站](M11_交接说明.md) · [M12 全局灾害与防护](M12_交接说明.md) · [联合验收记录](M11_M12_验收记录.md)

[灰线动物志 · 全图栖息地与刷新](Docs/Fauna/Ranges/README.md) · [初版八个族群](Docs/Fauna/Clans/README.md) · [初版族群实机视频](Docs/Fauna/Clans/Observation.mp4) · [生态调研](Docs/Fauna/生态调研.md) · [首期动物](Docs/Fauna/动物系统.md) · [飞行动物与末日异兽](Docs/Fauna/Frontier/README.md)

## 打开项目

首次拉取整合分支后，使用 Unreal Engine 5.8 构建 `AshFarmEditor` C++ 模块。工程、地图、蓝图和全部仓库网格均已入库，无需安装 Blender 或重新导入 FBX。

- **生活区**　双击 [查看生活区.cmd](查看生活区.cmd)，或在 Main 游玩时按 F 进入第一人称。鼠标控制朝向，WASD 行走，瞄准后按 E。面向灰线仓库，左边 03 号周转仓可扩容和收获，右边 01 号住宅床头能控制室内灯和休息。再按 F 回到原视角。

- **徒步探索**　Windows 下双击 [查看星环废土.cmd](查看星环废土.cmd) 从农场开始游玩。点一下游戏画面，WASD 行走，方向键或按住中键拖动转向，滚轮调远近，V 切换探索和农场视角。工程已打开时，启动器只切回原窗口，在 Main 的 Play 中按 V 即可。沿琥珀色路灯和编号路牌前进，参见[步行路线图](ArtSource/Greyline/Preview/ExpeditionMap.svg)。
- **查看模型**　Windows 下双击项目根目录的 [查看仓库内部.cmd](查看仓库内部.cmd) 可以从干燥间前的主通道开始模拟。双击 [查看灰线仓库.cmd](查看灰线仓库.cmd) 会从室外入口开始。按住鼠标右键配合 WASD 移动，左侧门内的登记台会显示本局库存。工程已经打开时，再次双击会切回原窗口。
- **试玩交互**　打开 `AshFarm.uproject`，在默认地图 `/Game/0_/Maps/Main` 中选择 Play。左键选中仓库后按 E 或直接右键查询，结果显示在 Output Log。按 B 在空地建造，选中床位后按 U 升级温室。两项操作都会同步扣除仓库木材。
- **昼夜交替**　每天从午夜计时，第一天从 06:00 开局。1 倍速下，一昼夜对应现实 60 分钟。开局后约 15 分钟到正午，30 分钟到黄昏，45 分钟到午夜。可在农场视角顶部切换 2 倍或 4 倍速，暂停时日月和阴影也会停下。
- **交易与补货**　在农场视角点击底部「交易站」，选择 ×1、×3 或 ×5，按本批总价出售收成或购入种子、木材和水。站内每日零点补货，仓库和余额跨日保留。
- **防灾与维修**　第 2 天中午开始轮换酸雨、沙暴和辐射。点击「灾害防护」查看耐久与减伤，或选中受损床位安排工人维修。开发版控制台可用 `FarmDisaster AcidRain 120` 立即触发酸雨，`FarmDisaster End` 结束灾害。
- **观察动物**　在 Main 点击「动物志」，按「地栖动物」「飞行动物」「末日异兽」查看附近活跃家庭、最近栖息地方向和时段。10 种生物共享全图 58 个栖息地，最多同时出现 5 群、18 只。点击「看全群」观察带幼和护巢，点「看幼体」切到近景。个体记录在本局内保留。按 Esc 退出，按 V 徒步探索。白天可在折光门北台寻找星枝鹿，在方舟断脊寻找锈翼鸢。

![晴天的灰线种子保全站、断桥与星环](Docs/Look/Forecourt.png)

[32 秒实机延时 · 从清晨到次日清晨](Docs/Look/DayCycle.mp4)

同一机位的 [清晨](Docs/Look/Dawn.png) · [正午](Docs/Look/Basin.png) · [黄昏](Docs/Look/Dusk.png) · [暮光](Docs/Look/Twilight.png) · [夜间](Docs/Look/Night.png)

[山谷月色](Docs/Look/Moon.png) · [逆光山谷](Docs/Look/Valley.png) · [沙暴](Docs/Look/Storm.png) · [种植床与终端](Docs/Look/Farm.png) · [晴天折光门](Docs/Look/Gate.png)

以下为早期版本的场景和路线演示。当前光照和配色以 [视觉规范](agent.md) 中的实机图为准。

[UE 场景短片](ArtSource/Greyline/Preview/UE_Expedition.mp4) · [折光门](ArtSource/Greyline/Preview/UE_Main_Planet.png) · [方舟货舱](ArtSource/Greyline/Preview/UE_Main_Hold.png) · [晶簇陨坑](ArtSource/Greyline/Preview/UE_Main_Rift.png) · [星港主街](ArtSource/Greyline/Preview/UE_Main_City.png)

[仓库入口](ArtSource/Greyline/Preview/UE_Main_Approach.png) · [装卸前场](ArtSource/Greyline/Preview/UE_Main_Loading.png) · [登记台与实时库存](ArtSource/Greyline/Preview/UE_Main_Registration.png)

## M01：种植床与土壤

- `APlantBed`：床位编号、土壤肥力/水分/温度、辐射/毒素参数，可在 Details 面板逐实例调整。
- 土壤品质按肥力分为贫瘠、普通、肥沃；对应生长演示倍率分别为 0.5、1.0、1.5。`SetSoilFertility` 会限制输入范围并刷新品质。
- 每块床包含碰撞盒和种植点，外观使用 PolygonFarm 的 `SM_Prop_PlantBox_Large_01`。在床位 0 启用了可观察的生长进度演示；真正的作物生命周期留给后续模块。
- `Main` 地图有六块独立编号的种植床；地面已扩展以容纳全部床位。

## M03：作物与种子配置

Main 保留六块原有床位，床位 0、1 在运行时分别自动种植胡萝卜和卷心菜；其余床位可通过 Details 测试按钮种植。作物数据来自 `Content/0_/Data/Plants.csv` 和 `DT_Plants`，种植点显示幼苗、生长期、成熟期模型。水分、肥力、温度、辐射和毒素共同影响生长，生长过程消耗床位水分。

成熟作物整批入库后清空床位，拒收时保留作物。M04 已接入种子扣除和正式仓库；在床位 Details 中选择“收获至农场仓库”即可入账。M03 的测试接收器仍可单独验证交付回执。[M03 操作与交接说明](M03_交接说明.md)

## 验证

在 UE 编辑器中打开 `Main`，检查 `PlantBed_M01_00` 至 `PlantBed_M01_05` 的参数，然后运行 PIE。已使用 UE 5.8 构建 `AshFarmEditor`，并通过地图重新加载、品质/倍率边界测试及六块床 `BeginPlay` 的运行日志检查。

## 素材

`Content/PolygonFarm` 是项目使用的第三方美术素材。仓库应保持私有，并由仓库维护者确认对素材的使用与分发权限。
