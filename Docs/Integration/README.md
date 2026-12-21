# 四区建筑与主线联调

合并提交 `bd6f6cf` 的两个父提交为 `62f5ec3` 和 `0b51dd3`。性能调整见 `94636e5`。开发与下载统一使用 GitHub 的 `main` 分支。旧版分段交付包不包含这次更新。

## 当前街区合并版

本地 `58224e7` 与上游 `a0427ef` 合并后，Main 沿用本地街区、可破坏玻璃和门头灯。35 个近景装饰网格应用上游距离场优化，保留 1,924,918 个渲染三角面和原材质槽。当前地面入口索引收录 805 个入口，已排除本地新增的 387 处废墟。

UE 5.8.4 实机复查通过 11 组共 846 项检查，另有 8 项原生自动化测试通过。首轮感染者测试等待时钟超时，武器测试会话提前退出，巡览变焦被战斗相机覆盖。等待农场时钟启动并修复巡览后，独立会话复测这三组均通过。[检查记录](StreetMerge.json)列出各组最终结果。日志仍有虚拟阴影贴图队列溢出警告，本次未重测帧时间。

[第一人称按键实机图](GlassAndKit.png)中，`H` 击碎瞄准的窗格，`M` 使用医疗包。巡览的 `End` 通过相机管理器放大，再按一次或换站恢复。模型登记与改造前后截图见[街区对照](../StreetDress/README.md)。

在独立的 UE 5.8.4 编辑器进程中启用 Python Editor Script Plugin 与 Editor Scripting Utilities。启动前设置以下环境变量，然后在停止游玩的 Main 中运行 [verify_main.py](../../Tools/Integration/verify_main.py)。可用逗号分隔的名称单独重跑任意一组，结果写入 `Saved/Integration`。未指定组名时，沿用上游的默认测试集合。

```powershell
$env:ASHFARM_INTEGRATION_SUITES = 'Infected,Arsenal,Glazing,Dress,Traversal,Streets,Tour,Farmstead,Rover,Fauna,Caldera'
$env:ASHFARM_VERIFY_DRESS_TOUR = '1'
$env:ASHFARM_STREET_COMPARE = '0'
$env:ASHFARM_STREET_VIEWS = 'CurbRise Tactile TactileCross Gatehouse Metro BrookWalk'
```

## 上游版本在 Main 中的检查

八组实机检查全部通过，共 629 项断言。[本次记录](Architecture.json)汇总各组结果、两处进屋追击、29 条实车路线及帧时间。复测时设置 `ASHFARM_INTEGRATION_SUITES=Roads,Infected,Rover,Farmstead,Lodge,Arsenal,Caldera,Fauna`。感染者会随机刷新，复测时断言总数可能变化。

- **驾车**　从农庄南门出发，在住宅区查看弯道和封闭院落。载具沿实际铺装路面行驶。分段驾驶测试覆盖 29 条路线，共 6.87 公里。布鲁克林、皇后区、哈莱姆和布朗克斯四条住宅路线的最大横向偏差分别为 6.3、9.3、7.3、10.5 厘米。各段单独发车。
- **追击**　感染者沿 1,653 段街道选择刷新点，按 24 米网格查询附近的曲线。1,192 个低层入口记录各自朝向，完全坍塌的住宅不再提供入口。实测曼哈顿塔楼和布鲁克林斜向入口时，墙面遮断视线，奔跑型感染者穿过门洞后追进室内并命中玩家。基地保护范围继续生效。
- **生态与旧盆地**　保留 206 处栖地的英文名称，按新建筑轮廓更新 24 处鸢和 22 处鹤的飞行高度。外域雕像与三座遗迹的巡览机位保留。额外拍摄街屋和水道时，在运行旧盆地检查前设置 `ASHFARM_FACADES=1`。

![从布鲁克林的室内看追进来的感染者](BrooklynDoor.png)

## 帧时间

在同一台电脑上运行 UE 5.8.3 的 AshFarmEditor Win64 Development，使用 D3D12 后台渲染、相同画质和 1600 × 1000 的启动窗口设置。每次独立启动后预热 60 帧，再走两圈固定路线。下表汇总两圈，单位为毫秒。每次观测宫首领出场的交互单独验证，不计入移动帧。

| 路段 | 帧数 | 优化前中位数 | 优化后中位数 | 优化前 P95 | 优化后 P95 |
|---|---:|---:|---:|---:|---:|
| 农庄 | 280 | 26.95 | 17.81 | 33.19 | 22.84 |
| 城区上空 | 420 | 23.47 | 16.79 | 30.56 | 21.62 |
| 04 引道 | 480 | 23.87 | 16.95 | 33.60 | 22.70 |
| 旧盆地主路 | 300 | 22.82 | 16.87 | 31.04 | 22.17 |
| 合计 | 1,480 | 24.14 | 17.03 | 32.97 | 22.47 |

对比采用优化前第二次启动的结果，首次加载新版建筑的结果也保存在[联调数据](Architecture.json)中。合计行按所有采样帧重新计算。超过 50 毫秒的帧从 6 次降至 1 次，最长间隔从 108.14 降至 64.62 毫秒。测量对象为编辑器 Slate 回调间隔，受后台负载和缓存影响，不能由此推算打包版帧率。日志中仍有大网格导航碰撞导出及非 Nanite 虚拟阴影标记队列溢出警告。

农庄构件按实例组装配完成后统一注册。感染者移动时一次写入位移和朝向。城市近景装饰省去未使用的距离场构建，重新打开 Main 验证了 35 块网格、3,100,490 个三角面和 385 米绘制距离。详见[建筑说明](../Architecture/README.md)。

## 复测方法

1. 在项目目录执行 `python -B Tools/Infected/export_roads.py --check` 和 `python -B Tools/Rover/check_roads.py`。若调整了地块，先同步街道、门位及动物栖地生成数据。
2. 编译 AshFarmEditor，在 UE 控制台执行 `Automation RunTests AshFarm.`。本次 55 项自动化测试全部通过。
3. 以渲染模式打开 Main，停止 Play。在专用编辑器中执行 [measure_play.py](../../Tools/Caldera/measure_play.py) 记录帧时间。另用 [verify_main.py](../../Tools/Integration/verify_main.py) 运行联调，通过 `ASHFARM_INTEGRATION_SUITES` 选择模块。每个模块都从一局新的 PIE 开始。
