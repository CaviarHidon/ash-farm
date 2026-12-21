# 布鲁克林 · 玫瑰别墅

在主地图 `/Game/0_/Maps/Main` 从基地向西北走，找带栗红色尖顶和白色围栏的两层住宅。前门门槛坐标约为 `(23600, -7410, 69)` 厘米。它占用布鲁克林 `(11, -4)` 的原住宅地块 `25480`。北街的[枫树小屋](../Maple/README.md)保留在原址。

![玫瑰别墅正面](Front.png)

## 看房

未启动工程时双击[查看玫瑰别墅.cmd](../../查看玫瑰别墅.cmd)。如果当前已在 UE 中打开 Main，可先停止游玩，在 Python 控制台运行以下两行。

```python
import os,runpy,unreal
os.environ["ASHFARM_ROOM_TOUR"]="villa"; runpy.run_path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+"/Tools/Maple/preview.py")
```

单击游戏画面后使用下列按键。看房脚本在当前游玩会话暂停街区敌人和巨兽的生成控制器。正常游戏仍在基地出生。

| 按键 | 操作 |
| --- | --- |
| Page Down / Page Up | 切换到下一处或上一处机位 |
| Home | 切换时间 |
| End | 从当前住宅院门外开始步行，可直接走上楼梯 |
| Insert | 在玫瑰别墅和枫树小屋之间切换 |
| Esc | 退出本次游玩 |

## 两层实景

| 区域 | 查看游戏画面 |
| --- | --- |
| 庭院 | [门廊和花径](Porch.png) · [后廊吊椅](Swing.png) · [黄昏](Dusk.png) · [夜景](Night.png) |
| 一层 | [玄关楼梯](Stair.png) · [音乐客厅](Music.png) · [钢琴与大提琴](Piano.png) · [环窗书架](Shelf.png) · [石壁炉与两只小狗](Hearth.png) · [厨房](Kitchen.png) |
| 二层 | [阅读角](Reading.png) · [碎花卧室](Bedroom.png) · [古董画室](Gallery.png) · [衣帽间](Closet.png) · [浴室](Bath.png) |

楼梯和房间可自由走动，前后门保持敞开。钢琴、画具、炉火、小狗和吊椅是静态陈设。参考图没有展示完整户型，厨房、浴室、衣帽间和部分木作沿用枫树小屋的组件，按新的窗洞和通道布置。

## 距离和资源

[住宅组件](../../Source/AshFarm/Private/StreetResidence.cpp)按玩家到各自前门的水平距离独立切换。两栋住宅都保留常驻碰撞和简化外观，玻璃沿用城市破窗系统。其他普通街屋仍按原分块加载。

| 玩家位置 | 住宅行为 |
| --- | --- |
| 接近到 36 米 | 异步请求精细资源，加载期间保留外观 |
| 进入 30 米 | 资源就绪后显示精细网格及灯光，隐藏简化外观 |
| 退到 30 米以外 | 卸下精细网格和灯光组件，恢复简化外观 |
| 超过 39 米 | 取消或释放请求，实际内存回收受其他引用和 UE 垃圾回收时机影响 |

玫瑰别墅的 14 组近景网格共有 361,543 个三角面，其中 9 组室内网格从 354,332 个减至 201,890 个。远景外壳仍为 19,032 个，独立碰撞为 2,616 个。统计来自 Blender 导出和 UE 导入的第 0 级网格，未计入城市窗格。

这次精简减少了重复书籍、花饰、摆件和小件倒角，保留钢琴、大提琴和画室等主要陈设。室内实机图和步行记录采自精简前的版本。精简后对照固定机位检查了模型，并核对碰撞几何，尚未复测游戏帧率。

[实机边界检查](streaming.json)记录两栋房屋各 9 个位置的请求、可见状态、组件数量及折返结果。[连续步行记录](walk.json)使用实际角色输入，依次走过院门、台阶、楼梯、二楼五处门口，返回前院后再次入户，穿过一楼到后廊。步行记录来自首次完整走通的 32 个检查点。微调屋面、后门和镜头后，重新通过 120 条路线、810 处入口、18 次距离切换及[基地和老街 20 个目标点](travel.json)。最后一次屋内复测在通过前 21 个检查点并下楼后手动退出，调整后的后门尚未重新步行通过。这些检查覆盖编辑器内游玩，未测打包版或整片街区同时采用新房型时的显存峰值和帧率。

## 维护

1. [住宅地块](../../Tools/M04/Warehouse/ny_villa.py)统一定义位置、楼层和窗格。模型以米为单位，局部 X 向东，Y 向北，Z 向上。两层地面相对庭院分别高 0.54 和 3.64 米。
2. 修改模型后在仓库根目录运行 `blender -b -t 4 --factory-startup --python-exit-code 1 -P Tools/Villa/build.py`。中间文件位于 `Saved/Villa`。两栋住宅的简化外观都由该脚本生成。共用材质位于 `/Game/0_/Maple`。
3. 关闭同工程编辑器，编译 AshFarmEditor。使用 UE 的 PythonScript 命令行依次运行 [import_parts.py](../../Tools/Villa/import_parts.py) 和 [install.py](../../Tools/Villa/install.py)。前者导入 17 项资产，后者把两栋住宅的软引用、灯位和独立碰撞写入 Main，并调用 [verify_expedition.py](../../Tools/M04/Warehouse/verify_expedition.py)。设置 `VILLA_PARTS` 为空格分隔的网格名时，可单独运行 install.py 重导指定网格并更新地图。
4. 地块变更时先重建 NY_Brooklyn 和 NY_Fit_01_02，再设 `VILLA_SITE=1` 运行导入脚本。窗格变更后重新运行 ny_glazing.py。复核 ny_clearance.py 和 ny_transit.py 的检查。
5. 开启渲染，在 Main 运行[看房脚本](../../Tools/Maple/preview.py)，设置 `ASHFARM_ROOM_TOUR=villa` 与 `MAPLE_CHECK=1` 可重新生成 `Saved/Villa/PIE` 中的机位、切换和步行记录。设置 `MAPLE_BOTH=1` 会继续复测枫树小屋。
