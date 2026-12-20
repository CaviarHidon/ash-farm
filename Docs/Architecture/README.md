# 灰烬农场 · 建筑巡览

打开[实机巡览](index.html)，选取区域后可用左右键切换 42 张画面。其中 14 张可拖动分界线，左侧来自项目原有的实机图，右侧来自本次 Main 运行。单幅画面展示本次近景。

可以从[布鲁克林的外梯](index.html#CityHomes)出发，对照[皇后区的山墙](index.html#CityGables)、[哈莱姆的阁楼](index.html#CityDormers)和[布朗克斯的窗间砖肋](index.html#CityBrickRibs)。看不同用途怎样影响立面，可以切到[中央车站](index.html#CityGrandCentral)、[肯尼迪机场](index.html#CityJFKArrivals)、[农庄筒仓](index.html#Silos)和[旧盆地的水道](index.html#Waterway)。

## 造型依据

灰线使用压缩的纽约街网。地标按项目已有的楼高、门位与街宽重构，普通建筑按街区和屋型选用当地做法。保留封窗、断电灯箱、沙尘和坍塌。实景照片及档案用于辨认构件与比例，未作为贴图导入。

1,166 栋住宅中，933 栋仍有上部结构，按实际轮廓补檐口、山墙和窗套。233 处全毁地块只补断砖与残管。另有 111 栋办公楼，首层和住宅一起按各自门位布置构件。五处地标逐座建模，20 类公共设施按用途细化。旧盆地的 15 栋街屋与 21 段水道沿用项目原创造型。

| 地区 | 取景与造型 |
| --- | --- |
| 布鲁克林 | 参照 [Warren Street 267 号](https://www.brownstoner.com/real-estate-market/boerum-hill-brooklyn-homes-for-sale-267-warren-street-wood-burning-fireplace-greek-revival-mantel/) 的檐口节奏。沿原屋檐安排托架，局部留出缺失的支座。 |
| 皇后区 | 参照 [Forest Hills Gardens 街景](https://www.kellardmedia.com/photoblog/following-nostalgia-back-to-forest-hills) 的木构山墙。支杆沿真实坡度收短，保留阁楼采光。 |
| 哈莱姆 | 参照[东 128 街 17 号保护档案](https://s-media.nyc.gov/agencies/lpc/lp/1237.pdf#page=5) 的老虎窗，折坡屋面补山花和金属包边。 |
| 布朗克斯 | 参照 [Grand Concourse 1212 号](https://6tocelebrate.org/site/1212-grand-concourse/) 的竖向砖肋与陶饰，内院转角沿原凹口收边。 |
| 商铺与高层 | 低层参考[百老汇 569–575 号](https://daytoninmanhattan.blogspot.com/2012/08/the-1882-rogers-peet-co-building-nos.html) 的铸铁门面。中城参考[西格拉姆大厦](https://myarchitecturalguide.wordpress.com/2018/10/01/seagram-building-mies-van-der-rohe/)的金属竖肋。屋顶按[百老汇与休斯顿街的水塔](https://www.phillips.com/detail/bernd-and-hilla-becher/154459)补木板、钢箍和铁架。 |
| 帝国大厦 | [86 层观景台](https://www.esbnyc.com/buy-tickets/86th-floor-observatory)的围栏和观景镜落在第一道高退台。入口另加格栅与扇形浮雕。 |
| 克莱斯勒大厦 | [装饰艺术学会图文档案](https://www.artdeco.org/_files/ugd/cfca41_b6cf603aa7cb4039a879d362b221c677.pdf#page=3)中的汽车装饰转化为车身饰带、轮毂及四角翼饰。 |
| 世贸一号 | 参考 [SOM 建筑照片](https://www.som.com/projects/one-world-trade-center/)，在基座分排安装倾角各异的折面鳍片。保留上部三角收分。 |
| 熨斗大厦 | 参考[纽约市地标保护委员会立面资料](https://www.nyc.gov/assets/lpc/downloads/pdf/presentation-materials/20201020/175-Fifth-Avenue.pdf#page=18)，将陶饰、窗套和檐下支座接到原有圆角船首。 |
| 时代广场 | 按[时代广场一号跨年球记录](https://onetimessquare.com/new-years-eve-ball/history)设计球面分片和支承桅杆。停在半空的球体和破损的检修平台属于游戏设定。 |
| 市政与交通 | 对照[纽约市政厅](https://www.nyc.gov/site/designcommission/archive/city-hall/architectural-history.page)、[中央车站](https://www.planning.org/greatplaces/spaces/2013/grandcentral.htm)、[消防站档案](https://s-media.nyc.gov/agencies/lpc/lp/2609.pdf)及[无线电城音乐厅](https://www.historictheatrephotos.com/Theatre/Radio-City-New-York.aspx)，分别采用五联窗、三联拱窗、车库浅拱和剧院侧灯箱。 |
| 两座机场 | 肯尼迪机场到达厅借用 [TWA 航站楼](https://archeyes.com/the-twa-flight-center-eero-saarinens-masterpiece-at-jfk-airport/)的翼形轮廓与分叉支柱。拉瓜迪亚机场参考 [B 航站楼](https://www.hok.com/projects/view/laguardia-airport-new-terminalb/)的轻型挑檐。 |

## 重建与复查

从项目根目录运行[查看建筑外观.cmd](../../查看建筑外观.cmd)，用 Page Up 和 Page Down 切换 25 个悬停机位。在已经打开 Main 的编辑器中，先停止 Play，把控制台切到 Python 并执行以下两行。场景时间和角色位置仅在本轮 Play 生效。

```python
import runpy, unreal
tour = runpy.run_path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir() + "Tools/M04/Warehouse/preview_rooms.py"), init_globals={"exterior_tour":True})
```

- [纽约近景](../../M04_仓库接入.md#近距离建筑细节)跟随原有 35 个分块。住宅、办公楼与废墟共用生成楼体时的朝向和实际轮廓。两座机场从陆侧入口一次生成两侧细节。旧有门位、灯位和原楼体碰撞保持不变。
- [避难屋的四面角舱](../../Tools/M04/Warehouse/build_shelter.py)随建造配方一起出现。用[临时建造测试](../../Tools/M04/Warehouse/verify_shelter.py)检查扣料、四向穿行和角舱阻挡。
- [默认农庄](../../Source/AshFarm/Private/Farmstead.cpp)在 Play 时装配。修改后编译 AshFarmEditor，打开 Main。使用 [农庄验证](../../Tools/Farmstead/verify.py)、[室内往返](../../Tools/Farmstead/interiors.py)和[住所验证](../../Tools/Farmstead/verify_lodge.py)检查入口、楼梯、工位与种植。
- [旧盆地](../../Tools/Caldera/masonry.py)沿用水道和街屋的原始地块、高差与转角。在 Blender 运行 [build_masonry.py](../../Tools/Caldera/build_masonry.py)，在 UE 执行 [import_masonry.py](../../Tools/Caldera/import_masonry.py) 和 [import_surfaces.py](../../Tools/Caldera/import_surfaces.py) 恢复独立材质。
- 在独立渲染编辑器启动前设置 `ASHFARM_FACADES=1`，执行 [verify_look.py](../../Tools/M04/Warehouse/verify_look.py)、农庄验证和[旧盆地验证](../../Tools/Caldera/verify_main.py)可追加立面特写。纽约机位另可从 [ny_views.py](../../Tools/M04/Warehouse/ny_views.py) 的 `EXTERIORS` 选取名称交给 [open_nyc.py](../../Tools/M04/Warehouse/open_nyc.py)。

## 净空与资源开销

[源模型净空检查](../../ArtSource/Greyline/Checks/ny_clearance.json)覆盖 1,197 个入口、1,044 条住宅和办公楼入户路径、1,653 段街道、68 个站台、10 座桥与两条隧道。UE 5.8.4 的 Main 碰撞检查通过全部入口。实走抽查了 61 条路线，角色抵达了全部 526 个目标点。

纽约 35 块近景网格的三角面总数从 2,089,769 增至 3,100,490。各分块沿用 385 米绘制距离，关闭碰撞和投影。旧盆地三个装饰网格从 80,328 面增至 113,952 面。以上是资源合计，单帧可见面数取决于机位。检查在渲染编辑器中完成，未测打包版本或头显帧率。

近景装饰的 `SM_NY_Fit_*` 在 Main 中不参与距离场光照，导入时将这些网格的 LOD 0 距离场分辨率比例设为零。街区主体仍提供碰撞、投影和距离场。首次打开旧资产时，UE 5.8.3 的构建日志记录了这 35 块装饰约 76.9 MB 的稀疏距离场数据。这一数值来自构建日志，不能用来推算常驻显存或安装包体积。

现有资产已更新，正常游玩无需重新导入。后续若要单独修复旧版近景分块，打开 Main 并停止 Play，设置环境变量 `ASHFARM_FIT_OPTIMIZE_ONLY=1` 后执行 [import_architecture.py](../../Tools/M04/Warehouse/import_architecture.py)。脚本检查场景用途，核对修改前后的三角面和材质槽，只保存设置有变动的近景网格。恢复常规导入前清除该变量。

本次与此前的编辑器日志中均出现过非 Nanite 网格的虚拟阴影贴图标记队列溢出警告。没有修改项目的阴影预算。评估头显性能时应留意街区切换和俯视机位的 GPU 帧时间。
