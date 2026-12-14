# 灰线动物志 · 南线与高空

本页保留第二期 12 个个体的模型细节、短片和验收记录。最新的 38 只生物见[族群与幼体说明](../Clans/README.md)。

[主地图实机短片](Observation.mp4) · [地栖动物](journal.png) · [末日异兽](beasts.png) · [首期动物](../动物系统.md)

![五种新增生物使用原模型在 Blender 中的同框布景](../../../ArtSource/Fauna/Frontier/Fauna.png)

上图用 Blender 另搭场景展示五种模型。下方各物种链接为 UE 主地图截图。

## 先看地魁，再找浮魇

在 Main 开局，农场视角点「动物志」→「末日异兽」选择 11 或 12。动物志跟随当前关卡中的个体，观察时游戏时间继续。点「下一只」会跨页签轮换，返回图鉴会停在对应分类。只切镜头不会触发遇敌。Esc 退出，按 V 转为徒步探索，沿南线的路牌向外走。

| 个体 | 在哪里看 | 观察重点 |
|---|---|---|
| [06 盐甲犰狳](armadillo.png) | 南坡盐滩 | 16:40 至次日 09:45 掘食。靠近会缩甲，地魁沿路走近或震吼也会打断掘食。 |
| [07、08 风帆鹤](crane.png) | 农场上空 | 日间成对绕场，19:10 后转为滑翔。浮魇接近或出现辐射时爬升避让。 |
| [09、10 镜斑月蛾](moth.png) | 南门外低空 | 前后翼分开拍动，18:00 至次日 07:30 展翅，受惊时散开高飞，酸雨或沙暴时贴地收翅。 |
| [11 裂颚地魁](maw.png) | 南线岩道 | 六足轮换支撑。警戒时转向并张颚，短冲后震吼，再停下喘息。 |
| [12 蚀月浮魇](veil.png) | 盆地上空 | 翼展约 22 米。翼尖、触须与尾部动作滞后于主翼。蓄势时抬翼，随后俯冲、回升。 |

地魁常态警戒距离为 13.2 米。它会先示警 1.8 秒，在此期间退到 16 米以外可让它放弃。若继续靠近，它会冲向示警开始时玩家在岩道上的最近一点。辐射下警戒距离扩大到 20.8 米，突进更快。浮魇从徒步玩家上方经过，水平距离小于 17.5 米时会先共鸣 2 秒，再俯冲 3 秒，随后回升 9 秒。辐射也可触发这组动作。酸雨和沙暴会让地魁退回岩窝、浮魇拉高。

本次采用非致伤遭遇。徒步靠近异兽会显示水平距离和当前状态，进入示警或震吼时可听到提示。野生动物和怪物不参与阻挡、农场点选或工人寻路，不改动仓储、资金和设施耐久。原有天气仍按 M12 规则影响设施。记录仅限本局。

## 从外形读懂行为

把盐甲犰狳的分带甲片压成紧贴背部的浅色护甲，缩甲时降低轮廓、收回头部。动作参考[圣迭戈动物园记录的犰狳贴地防御](https://animals.sandiegozoo.org/animals/armadillo)。飞行的远景靠剪影区分，风帆鹤伸直长颈，翼尖留深色飞羽，参考[康奈尔鸟类学实验室的美洲鹤照片](https://www.allaboutbirds.org/guide/whooping_crane/id)。月蛾则借鉴[密苏里州自然保护部门图鉴中的四枚眼斑和后翅长尾](https://mdc.mo.gov/discover-nature/field-guide/luna-moth)，给左右翅面各做两枚发光环。

两种异兽使用不同的预警动作。地魁停步、抬头，橙色发光裂隙衬出下颚的打开幅度。浮魇借鉴[美国国家海洋和大气管理局记录的蝠鲼菱形身体与宽大胸鳍](https://www.fisheries.noaa.gov/species/giant-manta-ray)，共鸣时先抬翼，便于从正下方看见腹部的环形发光结构。物种名称、体型、作息、辐射反应和数值均为游戏设定，模型与声音均由项目脚本生成。

## 模型与复现

| 模型 | 关节网格数 | 单只三角面 |
|---|---:|---:|
| 盐甲犰狳 | 7 | 13,470 |
| 风帆鹤 | 7 | 18,820 |
| 镜斑月蛾 | 7 | 8,328 |
| 裂颚地魁 | 16 | 29,564 |
| 蚀月浮魇 | 9 | 17,534 |

- 已导入 [46 个网格和 3 段音效](../../../Content/0_/Fauna)。[Blender 源场景](../../../ArtSource/Fauna/Frontier/Fauna.blend) 默认显示地魁，其他集合在大纲视图里逐个开启。五种模型在各自原点，预览时只开一个集合。
- [生物生成和栖地](../../../Source/AshFarm/Private/BasinAnimal.cpp) 负责路线、地表采样和听觉提示。[行为](../../../Source/AshFarm/Public/BasinEcology.h) 读取已存在的昼夜、辐射、沙暴和酸雨。[关节动画](../../../Source/AshFarm/Private/FrontierMotion.cpp) 使用厘米单位的[枢轴表](../../../Source/AshFarm/Private/FrontierRig.inl)。地面路线与空中椭圆航线预先定义，未实现全图动态避障。移动建筑、增设高塔或大改地形之后需要复查净空。
- 需要再生成时，在 Blender 4.3 后台执行 [build_fauna.py](../../../Tools/Fauna/build_fauna.py)，脚本参数使用 `-- --frontier`。附加 `--preview` 仅渲染合影。设置 `ASHFARM_FAUNA_SET=Frontier` 后在 UE Python 中运行 [import_fauna.py](../../../Tools/Fauna/import_fauna.py)。不设该变量时导入的是首期模型。
- [calls.py](../../../Tools/Fauna/calls.py) 使用 Python 标准库合成[地魁示警](../../../ArtSource/Fauna/Frontier/Calls/S_MawWarn.wav)、[震吼](../../../ArtSource/Fauna/Frontier/Calls/S_MawRoar.wav)和[浮魇共鸣](../../../ArtSource/Fauna/Frontier/Calls/S_VeilHum.wav)。通过 [import_calls.py](../../../Tools/Fauna/import_calls.py) 单独导入。录制、模型生成及导入均会更新同名文件，手工修改请另存。

## 本地验收

- 在同一版 Main 重跑[派工、交易和灾害防护](regression.json)，M10 的 32 项、M11 与 M12 联合的 78 项均通过。
- 使用 UE 5.8.3 编译 `AshFarmEditor Win64 Development`。整套 [34 项自动化测试](automation.json)通过，其中 [6 项新增测试](../../../Source/AshFarm/Private/Tests/FrontierEcologyTests.cpp)覆盖掘食、中断、警戒距离、突进目标、飞行和天气反应。
- [两局 Main 实测](main-pie.json)共 105 项通过。第二局里进入岩道时同时惊动了两种异兽。地魁震吼结束进入喘息时，浮魇正在俯冲。随后返回农场，等浮魇恢复巡航，再独立触发一次头顶预警，确认其实际下降超过 2.5 米。两局各生成 12 个个体。仓库容量占用、资金、相机返回、记录去重、重新开局和暂停均有断言。
- [地魁张颚](challenge.png) · [徒步预警](warning.png) · [辐射下的浮魇](swoop.png)。首次默认 D3D12 离屏测试在绘制 Slate 界面时出现访问冲突。后续离屏测试增加启动参数 `-norhithread`，项目渲染设置保持原样。地图仍会报告非 Nanite 虚拟阴影标记队列溢出，可能影响性能。团队使用的 UE 5.8.4、打包版和扬声器实际听感未复测。
- 复测时在单独的编辑器打开 Main，停止 PIE，执行 [verify_main.py](../../../Tools/Fauna/verify_main.py)，默认输出到 `Saved/Fauna`。脚本启用两局 PIE，使用 Slate 按钮，并在测试局中移动角色、触发天气。需要启用 PythonScriptPlugin 与 EditorScriptingUtilities。
- [实机短片](Observation.mp4) 使用 `-UseFixedTimeStep -FPS=24` 运行 [record.py](../../../Tools/Fauna/record.py)，随后通过 Blender 4.3 运行 [encode_clip.py](../../../Tools/Fauna/encode_clip.py)。共 392 帧，约 16.3 秒。为引出地魁突进，脚本在测试局中把角色放在岩道侧边，随后触发辐射。离屏录制时关闭声音，编码时根据行为时间点配入与游戏相同的三段 WAV。短片只收录异兽叫声。
