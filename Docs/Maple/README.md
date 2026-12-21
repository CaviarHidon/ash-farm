# 北街 · 枫树小屋

在 `/Game/0_/Maps/Main` 游玩。枫树小屋是基地北侧商业街后方、靠近弯道的一栋独立住宅。原住宅地块编号为 `(13, -7)`，原型编号为 `27286`。前门门槛的 UE 世界坐标约为 `(11300, 2365, 63)` 厘米。站在街面向北看，左手是秋树和信箱，右手是车道与独立车库。

关掉其他正在编辑同一工程的 UE 窗口后，双击 [查看枫树小屋.cmd](../../查看枫树小屋.cmd)。如果已经打开了 Main，先停止游玩，在 UE 的 Python 控制台中运行 `py D:/project/vr/ash-farm-team/Tools/Maple/preview.py`。脚本只在本次预览中接管镜头并暂停街区敌人，避免看房时角色受击返场。正常游戏仍从基地开始，街区战斗照常运行。

| 按键 | 操作 |
| --- | --- |
| Page Down / Page Up | 在 15 个机位间前后切换 |
| Home | 切换日照时段 |
| Insert | 切换至[玫瑰别墅](../Villa/README.md)或返回 |
| End | 回到前门外，恢复步行和游戏界面 |
| WASD 和鼠标 | 步行和转向。上台阶进门，立即向右转，楼梯沿右墙向上 |
| Esc | 退出本次游玩 |

## 实机机位

| 路线 | 机位 |
| --- | --- |
| 街面 | [正面](Front.png) · [门廊](Porch.png) · [黄昏](Evening.png) |
| 一楼 | [客厅](Living.png) · [沙发](Lounge.png) · [厨房](Kitchen.png) · [餐厅](Dining.png) · [入夜](Lamps.png) |
| 二楼 | [楼梯](Stair.png) · [主卧](Room.png) · [书房](Studio.png) · [宠物手作间](Pets.png) · [衣帽间](Closet.png) · [浴室](Bath.png) |
| 后院 | [露台](Garden.png) |

两栋住宅都按玩家与正门的水平距离独立切换。36 米内预载，30 米内显示精细模型和灯光，退出 30 米恢复简化外观，超过 39 米释放请求。详见[距离检查](../Villa/streaming.json)。

前后门固定在开启位置。独立车库为封闭外景。家具、炉火、动物和家电是静态陈设。两层共用游戏原有的日夜系统与破窗系统，灯具独立于街区故障线路。

枫树小屋的 13 组近景网格共有 593,623 个三角面，其中 8 组室内网格从 356,910 个减至 184,686 个。主要精简了衣物、鞋、桌面摆件、布料网格和小件倒角。统计来自 Blender 导出和 UE 导入的第 0 级网格。

## 实机复查

室内实机图和步行记录采自精简前的版本。精简后对照固定机位检查了模型，并核对碰撞几何，尚未复测游戏帧率。

UE 5.8.4 在 Main 中使用玩家角色做了[连续步行检查](walk.json)，从门前台阶进入一楼，沿 17 级楼梯到达楼上，逐个跨过五间房门，再下楼出门、重新进屋、经过厨房走到后院。28 个检查点全部通过，沿途没有传送。用 `verify_expedition.py` 复查原有的 120 条路线和 810 处出入口，均通过。另用 `verify_travel.py` 抽查[基地南门、绕行北街和一处老街住宅](travel.json)，20 个目标点复测通过。检查范围为编辑器内游玩，未验证打包版本或逐窗射击效果。

## 模型维护

- [地块与窗洞](../../Tools/M04/Warehouse/ny_maple.py)统一定义位置、层高和 14 组窗格。保留原始受损地块抽样，避免其他城区重新分配战损。该地块不再生成废墟、危房木牌或旧货箱。
- [房屋生成器](../../Tools/Maple/build.py)使用米制坐标，局部 X 向东、Y 向北、Z 向上。地面标高 0.15 米。相对庭院，一层地板高 0.48 米，二层高 3.58 米。13 组可见网格和 1 组简化碰撞分别导出。
- 常规室内修改后，用 Blender 后台运行 `blender -b -t 4 --factory-startup --python-exit-code 1 -P Tools/Maple/build.py`。中间文件存放在 `Saved/Maple`。在已关闭项目的前提下，用 UE PythonScript 命令行运行 [install.py](../../Tools/Maple/install.py)，启用 PythonScriptPlugin、EditorScriptingUtilities，保存本地材质、网格和 Main。如改动立面，使用[玫瑰别墅的生成器](../../Tools/Villa/build.py)同步重建 MapleFacade。正常游玩无需导入。
- 只在地块变化时重新运行 `build_basin.py -- --parts NY_Brooklyn` 与 `build_architecture.py -- --tiles NY_Fit_02_02`。二者在 `Tools/M04/Warehouse` 下，由 Blender 后台执行。用 UE PythonScript 运行 [site.py](../../Tools/Maple/site.py) 同步两个分块。仅窗格有改动时运行 `ny_glazing.py` 即可。
- 在独立的渲染编辑器中打开 Main，设定环境变量 `MAPLE_CHECK=1` 执行 [preview.py](../../Tools/Maple/preview.py)，可把实机图和角色步行记录写入 `Saved/Maple/PIE`。额外设置 `MAPLE_QUIT=1` 可在检查后退出专用编辑器。
