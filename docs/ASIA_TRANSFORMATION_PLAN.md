# 亚洲历史交互地图改造计划（Asia History Map Transformation Plan）

> 本项目衍生自开源项目 [DeanChensj/jiangshan-map](https://github.com/DeanChensj/jiangshan-map)（GPL-3.0），目标是将原本以中原王朝为中心视角的中国历史交互地图，重构为**多中心、去中原偏见、覆盖全亚洲的开源历史交互地图**。

---

## 1. 核心目标与已确认决策

| 维度 | 决策内容 |
|---|---|
| **地理范围** | **全亚洲（方案 A）**：`25°E — 146°E, 10°S — 58°N`。西起安纳托利亚/尼罗河口/红海/阿拉伯半岛，完整涵盖波斯高原、两河流域、内亚草原与绿洲、青藏高原、南亚次大陆、东南亚海陆群岛及东亚—日本列岛。 |
| **地图投影** | **Albers Equal-Area Conic（阿尔伯斯等积圆锥投影）**：中央经线 `λ₀ = 85°E`，双标准纬线 `φ₁ = 15°N`、`φ₂ = 45°N`。消除墨卡托投影在高纬度（西伯利亚 3–4× 膨胀）与低纬度（印度/南洋压缩）之间的面积失真，实现全亚洲 1:1 真实面积比例，并配合古典经纬网弧线（Graticule）呈现欧亚草原走廊的地球曲率。 |
| **时间轴规划** | 先在现有时间跨度上打通全亚洲引擎与 MVP；**阶段 3** 将时间起点向前推至古典时代早期（如公元前 550 年阿契美尼德波斯建立 / 轴心时代或更早）。 |
| **MVP 首个示范断代** | **10–14 世纪（907 — 1368）**：东亚多国体系（辽/北宋/南宋/西夏/金/大理/吐蕃诸部/高丽/大越）与内亚-西亚突厥-波斯伊斯兰世界（萨曼/喀喇汗/伽色尼/塞尔柱/西辽/花剌子模/德里苏丹国），直至大蒙古国与四大汗国（元、伊利汗国、察合台汗国、金帐汗国）。 |
| **发布与开源策略** | 公开开源在线网站（推回 GitHub，GPL-3.0）。保留上游 `DeanChensj/jiangshan-map` 与 `aourednik/historical-basemaps` 的署名；剥离/禁用原仓库中受哈佛 CHGIS V6 非商业不可再分发条款限制的内地州县细界数据（`prefectures`），确保公开站点 100% 开源合规。 |

---

## 2. 源码级症结分析（原仓库的“中原中心”耦合点）

1. **投影与画布裁剪墙**：`js/app.js` 与 `scripts/build_terrain_tiles.py` 硬编码墨卡托画框 `west: 66, east: 142, south: 14, north: 55`，导致东经 66° 以西（伊朗、两河、阿拉伯、高加索）及南亚南部、马来群岛被截断。
2. **政权二等公民机制（`role: 'neighbor'`）**：非中原政权被标为 `neighbor`（`tint: null`），不入主图例、无疆域对比残影、点击无档案面板，`_polityAt()` 明文优先命中中原政权。
3. **单线朝代时间轴（`DYNASTY_DATA`）**：18 个中原朝代容器统治全图标题与目录结构；`CHINESE_ERA_SPANS` 仅报中原正统年号。
4. **地形瓦片墨卡托耦合**：`js/app.js` 的 `_terrainTilesFor` / `_updateTerrainTiles` 假定缩放瓦片是 Web 墨卡托经纬度网格并直接以轴对齐 `<image>` 贴到 SVG，切换到圆锥投影后必须改为 **SVG 投影平面坐标四叉树瓦片**。
5. **比例尺墨卡托公式硬编码**：`_updateScaleBar` 使用 `(111.32 * cos(lat)) / scale`，必须改为视口中心实测大圆距离 `greatCircleKm`，以适配任意投影。
6. **单向度史料与城邑沿革**：`milestone_sources.js` 仅引二十四史与《资治通鉴》；`atlas_genealogy.js` 强绑定中国现代省级边界与 18 朝代表格。

---

## 3. 分阶段实施路线图

### 阶段 0：项目立项、开源合规清理与品牌重塑（已完成）
- [x] 建立本改造计划文档 `docs/ASIA_TRANSFORMATION_PLAN.md`。
- [x] 移除 `index.html` 中绑定 `deanchen.me` 的 `atlas-wrapper-guard` 镜像拦截横幅与弹窗（避免部署到自己 GitHub Pages / 域名时被拦截）。
- [x] 更新页面标题、meta 描述、页眉品牌标识为 **亚洲时序 · Asia History Map**，保留对上游 `DeanChensj/jiangshan-map`（GPL-3.0）及 `aourednik/historical-basemaps`（GPL-3.0）的署名。
- [x] 开源合规隔离：前端默认关闭/隐藏非再分发许可的 CHGIS V6 郡县细界层（`#chk-prefectures` 默认取消勾选，`#grp-prefectures` 默认隐藏），为公开部署扫清障碍。

### 阶段 1：Albers 等积圆锥投影改造与全亚洲底盘升级（已完成）
- [x] **实现 `AlbersProjector`（替换 `MercatorProjector`）**：
  - 范围：`25°E — 146°E, 10°S — 58°N`，`λ₀ = 85°E`，`φ₁ = 15°N`，`φ₂ = 45°N`。
  - 提供闭合解析正算 `toScreen(lng, lat)` 与反算 `toGeo(x, y)`，保留 `pointInShape`、`ringToSvgPath`、`smoothRingToSvgPath`、`greatCircleKm` 全部接口，导出 `window.AlbersProjector` 并保留 `window.MercatorProjector` 兼容别名。
  - 对长跨度直线段（> 2.0°）增加自动插值加密，确保国界与海路平滑贴合圆锥曲率。
- [x] **古典经纬网格图层（Graticule）**：
  - 在 SVG 中新增 `#grp-graticule` 图层及图层开关 `#chk-graticule`，绘制 15° 经纬弧线与度数标注。
- [x] **重写全亚洲宣纸地形渲染与瓦片管线**：
  - 新增 `scripts/build_terrain_albers.py`：拉取公开 AWS Terrarium / SRTM DEM 瓦片，按 **Albers 投影后的 SVG 平面坐标** 渲染全亚洲宣纸设色地形底图 `assets/terrain_relief.webp`（2320×1560）与 `assets/terrain_relief_mobile.webp`（1160×780），以及 Albers SVG 四叉树缩放瓦片与 `assets/terrain/index.json`（`projection: "albers-svg"`）。
  - 升级 `js/app.js` 的 `_terrainTilesFor` / `_updateTerrainTiles`，原生支持 `albers-svg` 平面四叉树瓦片。
- [x] **重构比例尺与默认相机视野**：
  - 修复 `_updateScaleBar()`：使用视口中心两点 `toGeo` + `greatCircleKm` 实测每像素公里数，精确适配 Albers 等积投影。
  - 更新默认相机视野，首屏呈现全亚洲宏大格局。
- [x] **引擎“去中心化”解耦**：
  - 解除 `role === 'neighbor'` 的二等公民封锁：支持 `peer` / `nomad` / `tributary` 角色及任意带 `tint` 设色的政权进入图例、悬停高亮与一等公民渲染；同步更新 `js/quiz_poster.js` 投影回退逻辑。
  - （注：全亚洲跨区域水系矢量如两河、阿姆河、印度河、恒河将在阶段 2 与 10–14 世纪全亚洲政权数据一并导入补齐。）

### 阶段 2：MVP 标杆断代——10–14 世纪多元亚洲（907 — 1368）（已完成）
- [x] **数据源自动化导入**：编写 `scripts/import_asia_medieval.py`，从 `aourednik/historical-basemaps`（GPL-3.0）提取 `1000 / 1100 / 1200 / 1279` 全亚洲政权轮廓，经裁剪抽稀与设色后接入 `data/atlas/{beisong,nansong,yuan}/*.geojson`，并通过 `node scripts/build_atlas.js` 重新编译全部 VLQ 快照包。
- [x] **平等呈现 10–14 世纪亚洲诸强**：辽、宋、西夏、金、大理、吐蕃、高丽、大越、日本与白益王朝、大塞尔柱帝国、伽色尼、喀喇汗国、法蒂玛/阿尤布/马穆鲁克、拜占庭、西辽、花剌子模、德里苏丹国、朱罗、高棉、室利佛逝、满者伯夷及蒙古四大汗国（元、伊利汗国、察合台汗国、金帐汗国）全面平等设色、进入图例并补齐政权档案。
- [x] **多文明平行纪年与去中心时间轴**：时代标题去单线中原化（`辽宋夏 · 塞尔柱盛世` / `金宋西辽 · 蒙古崛起` / `蒙古四大汗国 · 欧亚大联通`）；公元 622 年后自动并列显示伊斯兰希吉拉历（AH）。
- [x] **全亚洲水系与跨文明走廊 + 多方史料互证卡片**：新增 `js/asia_hydro_patch.js`（两河、阿姆河、锡尔河、印度河、恒河、湄公河、伏尔加河、里海、咸海）与 `js/asia_medieval_patch.js`（澶渊岁币与榷场走廊、蒙古站赤驿道、印度洋—波斯湾海路，以及 12 条涵盖波斯/阿拉伯/蒙古/党项/汉文史料互证的多视角大事卡）。

### 阶段 3：向两端扩展全时段亚洲史
- [ ] **7–9 世纪（600 — 907）**：阿拔斯/倭马亚哈里发、吐蕃帝国、唐帝国、突厥/回鹘汗国、粟特城邦、南诏、室利佛逝、印度三方争霸；重点打磨 **751 怛罗斯之战**、**大非川之战**、**长庆唐蕃会盟** 与 **巴格达智慧宫** 多视角专题。
- [ ] **古典时代（将时间轴前推至前 550 年或更早）**：阿契美尼德波斯、亚历山大与巴克特里亚、安息、萨珊波斯、孔雀/贵霜/笈多、匈奴/柔然/嚈哒与战国秦汉魏晋南北朝。
- [ ] **后蒙古时代至近现代（1368 — 今）**：帖木儿帝国、奥斯曼—萨法维—莫卧儿三大火药帝国、乌兹别克诸汗国、**准噶尔汗国**（清—准—俄—藏百年内亚博弈）、印度洋贸易网络与近代转型。

---

## 4. 进度日志

- **2026-12-11**：完成仓库源码诊断、投影方案论证（Albers Equal-Area Conic），确立项目计划文档；启动阶段 0 与阶段 1 实施。
