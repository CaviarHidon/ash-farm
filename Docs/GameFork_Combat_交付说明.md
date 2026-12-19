# GameFork 战斗纵切片交付说明

基线是 Gitee `master` 的 `038413853f4521df1eaef4eaed6c408986db82cf`。工作分支是 `GameFork`。

## 已实现

- Main 的城市路线运行时生成两个固定搜刮箱。城市箱提供 CC0 步枪、5.56 弹药、净水、木材和胡萝卜种子，盆地引道箱提供弹药、废料和净水。
- `UExpeditionLoadoutComponent` 挂在实际 Main Pawn 上，保存武器、弹药、HP 和本次远征携带物资。控制器只通过它的接口射击、受伤、拾取和存入。
- `FarmPlayerController` 保留原农场选择/建造/右键移动。徒步视角下左键射击，E 或右键对着 `IFarmInteractable` 物件进行交互，右键没有命中物件时回退到地面移动。第一人称视角也能用左键开火。
- 成年 Maw 首领有独立 Visibility HitProxy、500 HP 和 Bellow 近战伤害窗口。玩家有 0.8 秒无敌帧和可恢复倒地状态。
- `ABasinPopulation::DefeatClan` 标记击败族群、清理整族并阻止 Refresh 重新生成。战利品缓存只在首次击败时生成一次。
- 回到灰线仓库后，远征包通过同一库存 `AddResource` 存入。库存满时只扣已接受的数量，未接受物资继续留在包中。交易表新增 Maw 战利品和废料回收报价。
- Quaternius Assault Rifle 通过 Poly Pizza 页面获取，页面标注 Public Domain / CC0 1.0。原始 glb、转换 FBX、来源和许可证记录位于 `ArtSource/Combat`。没有集成未经授权的 Helldivers 提取模型，角色继续使用项目已有骨架与原创灰线装甲视觉。

## 已验证

- `AshFarmEditor` Development 编译通过。最后一次测试编译包含 `CombatTests.cpp`。
- Combat Automation 通过：
  - `AshFarm.Combat.ResourceDefinitions`
  - `AshFarm.Combat.MawWarningAndDamageWindow`
- M0 命令单独执行通过，日志显示找到 16 个测试，16 个 `Test Completed` 均为 `Result={Success}`，覆盖 M03 至 M07 的既有回归。
- CC0 步枪 FBX 导入成功，`/Game/0_/Combat/SM_AssaultRifle` 已生成，导入器 0 error、2 条网格法线警告。
- M11 交易 CSV 重新导入 `DT_TradeItems` 成功，脚本返回 0 error、0 warning。
- 固定缓存坐标经过 `verify_expedition.py` 路线坐标转换和 UE 路线探针核对，未保存 Main 地图。

## PIE 现状

`verify_pie.py` 已准备好，但当前自动启动的专用渲染编辑器没有产生 `Saved/Combat/pie-vertical.json`，因此没有把这次无报告运行计作通过。无渲染自动化已经通过，真实缓存/射击/奖杯/回仓仍需在打开 UE 编辑器后通过 Python 控制台执行以下命令完成最终人工验证：

```python
import unreal
from pathlib import Path
root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root / "Tools/Combat/verify_pie.py").read_text(encoding="utf-8"))
```

开发构建还提供 `CombatProbe` Exec 入口，可在真实 Main GameWorld 下一帧执行同一组状态检查并写入 `Saved/Combat/runtime-probe.json`；本次 headless `-game` 启动没有产生该文件，因此该入口也不计作实测证据。

验收顺序是城市箱拾取步枪和弹药，切到徒步/第一人称，在旧盆地对 Maw 射击，确认 HP 下降和 Bellow 伤害，击败后只出现一个奖杯箱，拾取后回灰线仓库确认 `Maw_Trophy` 入库和背包剩余资源按容量保留。
