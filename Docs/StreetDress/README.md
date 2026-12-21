# 街区改造与实机检查

[打开对比页](index.html) · [成品模型与授权](Assets.md) · [项目视觉规范](../../agent.md)

直接打开 Main 即可游玩。成品模型、材质、贴图和布局都已随工程保存。查看原图时可在对比页前九个机位打开“拖动对比”，左边是改造前的同机位实机画面。用方向键换图，聚焦分隔线后可用方向键微调对比位置。

双击[查看街区改造.cmd](../../查看街区改造.cmd)开始 16 站巡览。点一下画面，用 `Page Down` 和 `Page Up` 切换机位，`Home` 切换时段，`End` 放大或还原。第 1 站看北街的檐口和砖墩，第 3 站在商铺门口看灯光，第 4 到 11 站沿道路看铺装和设备，第 12 到 16 站看干谷旧街。已打开工程时，启动器会唤回原窗口。请在 Main 停止游玩后，通过“工具 → 执行 Python 脚本”运行 [preview_dress.py](../../Tools/M04/Warehouse/preview_dress.py)。巡览与复查脚本需要 Python Editor Script Plugin。

## 场景构成

| 部分 | 实机数量 | 位置与用途 |
| --- | ---: | --- |
| 建筑与水塔 | 39 | 干谷及旧货场共 31 处公寓、店铺、加油站、棚屋和废墟，另有 8 座屋顶水塔。按静态外景设置碰撞，没有为新增整楼添加可交互室内。 |
| 街屋立面 | 19,383 | 选取 11 种砖石构件，沿用原街屋的开间、入户位置和可破坏玻璃。 |
| 道路与人行道 | 13,601 | 沿 789 段标准道路（中心线共 34.63 公里）铺设沥青，接入 155 个十字路口、105 个丁字路口和人行道，另铺设干谷旧路。保留原碰撞、修补、标线、坡口和弯道。 |
| 街边设备 | 1,124 | 11 种成品设备，包括消防栓、井盖、配电柜、长椅、空调、手推车和隔离墩。 |

合计 33 种静态网格、34,147 处摆放。另有 20 盏能投射阴影的门头灯，灯光随距离淡出。材质使用原始贴图的颜色、法线和表面参数，整楼通过第二套 UV 叠加细颗粒。日照与后处理参数以[项目视觉规范](../../agent.md)为准。

`Content/0_/Streetworks` 存放 `SM_Trade*` 和 `Districts.bin`，子目录 `Finishes` 存放 36 个材质与 85 张贴图。`Districts.bin` 装配立面、道路和街具。建筑与水塔由 Main 的 `GreylineTradeBlock` 标签标识，灯具用 `GreylineTradeLight` 标识，不能把整楼重复写入街具实例。

## 需要重建时

下列命令从仓库根目录运行。只改摆放时，运行[街景生成器](../../Tools/M04/Warehouse/city_kit.py)会重写全城实例文件。后两项命令只读场景并输出检查结果。

```powershell
python -B Tools/M04/Warehouse/city_kit.py
python -B Tools/M04/Warehouse/dress_buildings.py
python -B Tools/M04/Warehouse/audit_dress.py --out Saved/StreetDress/audit.json
```

换模型、改建筑点位或灯光时，先保存工作并关闭该工程，再用 UE 5.8 的 PythonScript 命令行工具运行 [import_dress.py](../../Tools/M04/Warehouse/import_dress.py)。请把下方引擎目录替换为本机安装位置。脚本会重新导入资产并保存 Main。只更新点位与灯光时可在运行前设置环境变量 `ASHFARM_DRESS_MAP_ONLY=1`，完成后移除该变量。

```powershell
$editor = 'D:\Epic Games\Library\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = (Resolve-Path .\AshFarm.uproject).Path
$script = (Resolve-Path .\Tools\M04\Warehouse\import_dress.py).Path
& $editor $project -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities -run=pythonscript "-script=$script" -unattended -NullRHI
```

[美术源文件](../../ArtSource/Greyline/StreetDress)含 FBX、纹理与 `dress.json`，常规导入无需联网。重新从供应商文件拆分时，按 [unpack_buildings.mjs](../../Tools/M04/Warehouse/unpack_buildings.mjs)、[dress_facades.py](../../Tools/M04/Warehouse/dress_facades.py)、[dress_roads.py](../../Tools/M04/Warehouse/dress_roads.py) 和 [dress_fixtures.py](../../Tools/M04/Warehouse/dress_fixtures.py) 的文件头准备缓存，把 33 件 GLB 放到 `Saved/StreetDress/Models`，最后用 Blender 后台运行 [build_dress.py](../../Tools/M04/Warehouse/build_dress.py) 生成美术源文件。

## UE 5.8.4 复查

在渲染模式打开 Main，停止游玩后逐项运行脚本，等当前一局结束再运行下一项。

| 检查 | 本次结果 |
| --- | --- |
| [场景与材质](../../Tools/M04/Warehouse/verify_dress.py) | 15 项通过，31 张截图。检查了装配数量、灯具、整楼碰撞、材质槽及第二套 UV。默认输出到 `Saved/StreetDress/After`。 |
| [巡览](../../Tools/M04/Warehouse/verify_street_tour.py) | 以 `ASHFARM_VERIFY_DRESS_TOUR=1` 启动编辑器，16 站共 60 项通过，包含切站、时段和变焦。 |
| [昼夜与天气](../../Tools/M04/Warehouse/verify_look.py) | 39 项通过，111 张截图。覆盖农庄、四区、布鲁克林桥、月夜和沙暴。 |
| [破窗交互](../../Tools/M04/Warehouse/verify_glazing.py) | 118 项通过，包含原有建筑与候车亭。 |
| [路缘坡口](../../Tools/M04/Warehouse/verify_streetworks.py) | 488 个坡口，1,464 个高度样本均在 1.7 mm 容差内。 |
| [胶囊体通行](../../Tools/M04/Warehouse/verify_expedition.py) | 120 条路线与 810 个入口通过。 |
| [角色步行抽查](../../Tools/M04/Warehouse/verify_travel.py) | 本轮抽查农庄南门、到 Q 线的全程、南场站、布鲁克林桥、医院和三间商铺，8 条均到达目标。 |
| [源模型净空](../../Tools/M04/Warehouse/audit_dress.py) | 检查 3,504 条路径、237,641 块建筑窗格及 327 块街景玻璃，未检出与新增模型冲突的包围盒。 |

[场景检查记录](Scene.json) · [净空记录](Clearance.json) · [通行与入口记录](Expedition.json) · [步行抽查记录](Walks.json) · [坡口检查记录](Grades.json)

改造前和改造后的编辑器日志均有非 Nanite 网格的虚拟阴影贴图队列溢出提示。本次验证没有对打包版本或目标设备做帧率与显存基准测试。
