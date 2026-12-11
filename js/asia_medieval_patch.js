/**
 * Phase 2 MVP: Pluralistic 10th-14th Century Asian History Extension (960-1368 CE)
 * De-centers Song/Yuan era titles, injects Pan-Asian settlements, multi-perspective milestones
 * (Arabic/Persian, Inner Asian/Mongol, Tibetan, East Asian sources), treaty/tribute & Eurasian
 * exchange corridors, and first-class polity profiles for West/Inner/South/Southeast Asian empires.
 */
(function () {
  'use strict';
  const DYNS = window.DYNASTY_DATA || [];
  const LORE = (window.ATLAS_LORE_DATA = window.ATLAS_LORE_DATA || {});
  const CORRIDORS = (window.CORRIDOR_DATA = window.CORRIDOR_DATA || []);

  // 1. De-centered Era Framing + Pan-Asian Settlements & Multi-Perspective Milestones
  const ERA_UPGRADES = {
    beisong: {
      title: '辽宋夏 · 塞尔柱盛世',
      badge: '辽宋夏',
      summary:
        '10—12世纪初，亚洲呈现多极并立格局：东亚形成辽、北宋、西夏、大理、吐蕃、高丽并存的多国体系，以《澶渊之盟》《庆历和议》等条约与岁币维系均势；中亚与西亚则是白益王朝、伽色尼、喀喇汗国与大塞尔柱帝国主导的突厥—波斯伊斯兰黄金时代，南亚朱罗王朝与室利佛逝纵横印度洋海贸。',
      extraSettlements: [
        { name: '巴格达', modern: '伊拉克巴格达', coord: [44.37, 33.31], rank: 'capital' },
        { name: '伊斯法罕', modern: '伊朗伊斯法罕', coord: [51.67, 32.65], rank: 'capital' },
        { name: '撒马尔罕', modern: '乌兹别克斯坦撒马尔罕', coord: [66.96, 39.65], rank: 'major' },
        { name: '布哈拉', modern: '乌兹别克斯坦布哈拉', coord: [64.42, 39.77], rank: 'major' },
        { name: '伽色尼', modern: '阿富汗加兹尼', coord: [68.42, 33.55], rank: 'capital' },
        { name: '巴拉沙衮', modern: '吉尔吉斯斯坦布拉纳', coord: [75.25, 42.75], rank: 'capital' },
        { name: '君士坦丁堡', modern: '土耳其伊斯坦布尔', coord: [28.98, 41.01], rank: 'capital' },
        { name: '开罗', modern: '埃及开罗', coord: [31.24, 30.04], rank: 'capital' },
        { name: '吴哥', modern: '柬埔寨暹粒', coord: [103.87, 13.41], rank: 'capital' },
        { name: '巨港（室利佛逝）', modern: '印尼巨港', coord: [104.75, -2.99], rank: 'capital' },
        { name: '坦焦尔', modern: '印度坦贾武尔', coord: [79.13, 10.79], rank: 'capital' },
      ],
      extraMilestones: [
        {
          year: 1005,
          site: '澶州（濮阳）',
          headline: '澶渊之盟：辽宋互称南北朝与兄弟之国，北宋岁输银十万两、绢二十万匹并设榷场互市',
          coord: [115.03, 35.76],
          perspectives: [
            { lens: '地缘外交视角', source: '《辽史·圣宗纪》/ 陶晋生', text: '打破中原“天无二日”的朝贡幻想，确立两个平等主权帝国的正式外交边界与常驻使节制度。' },
            { lens: '财政与贸易真相', source: '《续资治通鉴长编》', text: '外部视角下岁币近似保护费，但宋方以军费百分之一的代价换得北部和平，并通过榷场丝茶贸易回笼大量白银。' },
          ],
        },
        {
          year: 1040,
          site: '丹丹坎（梅尔夫）',
          headline: '丹丹坎之战：图赫里勒率塞尔柱突厥大败伽色尼王朝，统一伊朗高原开启“突厥—波斯时代”',
          coord: [61.4, 37.4],
          perspectives: [
            { lens: '波斯史料', source: '白哈基《马苏德史》', text: '详录伽色尼重装象军与宫廷军队在呼罗珊旱漠中不敌突厥轻骑机动消耗战的过程。' },
            { lens: '欧亚史意义', source: '《剑桥伊朗史》', text: '塞尔柱人随后入主巴格达与安纳托利亚，深刻重塑中东、中亚乃至拜占庭的民族与政治版图。' },
          ],
        },
        {
          year: 1044,
          site: '兴庆府（银川）',
          headline: '庆历和议：西夏李元昊“外藩内帝”周旋辽宋之间，北宋岁赐银绢茶换取河西和平',
          coord: [106.23, 38.49],
          perspectives: [
            { lens: '党项本土视角', source: '西夏文官印与《天盛律令》', text: '对内自称“大白高国”皇帝（兀卒），以独立法典与文字治理河西走廊丝路咽喉。' },
            { lens: '朝贡体系解构', source: '《宋史·夏国传》', text: '宋廷以“岁赐”掩饰财政输纳，换取李元昊表面称臣，实为典型均势勒索与战略买和平。' },
          ],
        },
        {
          year: 1055,
          site: '巴格达',
          headline: '塞尔柱苏丹图赫里勒入主巴格达，兴办尼扎米亚学院，海亚姆等引领伊斯兰天文与代数学高峰',
          coord: [44.37, 33.31],
          perspectives: [
            { lens: '阿拉伯史料', source: '伊本·艾西尔《历史大全》', text: '记述塞尔柱苏丹与阿拔斯哈里发形成“政教二元”合作体制，确立逊尼派正统复兴。' },
            { lens: '科技史视角', source: '欧麦尔·海亚姆《代数学》', text: '伊斯法罕天文台制定出精度超越格里高利历的《贾拉利历》，其天文算法后来经蒙元深刻影响东亚。' },
          ],
        },
      ],
    },

    nansong: {
      title: '金宋西辽 · 蒙古崛起',
      badge: '金宋蒙',
      summary:
        '12—13世纪，女真金、南宋、西夏、大理在东亚鼎立；耶律大石西迁中亚建西辽，卡特万之战震撼伊斯兰世界；花剌子模与德里苏丹国雄踞中亚、南亚；1206年成吉思汗统一蒙古草原，旋即横扫欧亚，开启陆权帝国大整合。',
      extraSettlements: [
        { name: '撒马尔罕', modern: '乌兹别克斯坦撒马尔罕', coord: [66.96, 39.65], rank: 'capital' },
        { name: '虎思斡耳朵（巴拉沙衮）', modern: '吉尔吉斯斯坦布拉纳', coord: [75.25, 42.75], rank: 'capital' },
        { name: '玉龙杰赤', modern: '土库曼斯坦库尼亚乌尔根奇', coord: [59.15, 42.32], rank: 'capital' },
        { name: '德里', modern: '印度德里', coord: [77.21, 28.61], rank: 'capital' },
        { name: '哈拉和林', modern: '蒙古国哈尔和林', coord: [102.83, 47.20], rank: 'capital' },
        { name: '巴格达', modern: '伊拉克巴格达', coord: [44.37, 33.31], rank: 'capital' },
        { name: '开罗', modern: '埃及开罗', coord: [31.24, 30.04], rank: 'capital' },
        { name: '拉萨', modern: '中国西藏拉萨', coord: [91.11, 29.65], rank: 'major' },
        { name: '吴哥', modern: '柬埔寨暹粒', coord: [103.87, 13.41], rank: 'capital' },
      ],
      extraMilestones: [
        {
          year: 1141,
          site: '撒马尔罕（卡特万）',
          headline: '卡特万之战：耶律大石西辽大败塞尔柱苏丹桑贾尔，确立中亚河中霸权并催生“祭司王约翰”传说',
          coord: [66.96, 39.85],
          perspectives: [
            { lens: '阿拉伯史料', source: '伊本·艾西尔《历史大全》', text: '称此役为伊斯兰世界在河中遭遇的最惨重失利之一，但亦承认西辽菊儿汗宽容宗教、允许穆斯林自治。' },
            { lens: '内亚史意义', source: '巴托尔德《蒙古入侵时期的突厥斯坦》', text: '西辽将契丹—汉式官制与草原霸权、伊斯兰绿洲财政融为一体，是蒙古帝国前最重要的跨文明帝国实验。' },
          ],
        },
        {
          year: 1206,
          site: '斡难河 · 德里',
          headline: '同年欧亚双变：铁木真于斡难河称成吉思汗建大蒙古国；艾巴克在北印度建立德里苏丹国',
          coord: [109.5, 48.8],
          perspectives: [
            { lens: '蒙古史料', source: '《蒙古秘史》', text: '以千户制打破旧氏族壁垒，将草原诸部重塑为高度纪律化的跨欧亚军事与行政机器。' },
            { lens: '南亚史料', source: '明哈吉《纳西尔史》', text: '德里苏丹国随后成为中亚波斯学者、工匠躲避蒙古西征的避难所，催生印波文化大融合。' },
          ],
        },
        {
          year: 1219,
          site: '讹答剌 · 撒马尔罕',
          headline: '成吉思汗西征花剌子模，连克讹答剌、布哈拉与撒马尔罕，哲别速不台长驱高加索与钦察草原',
          coord: [68.3, 42.85],
          perspectives: [
            { lens: '波斯史料', source: '志费尼《世界征服者史》', text: '亲历并记录花剌子模崩溃的惨烈与蒙古军严谨的情报、攻城和站赤后勤体系。' },
            { lens: '经济史视角', source: '杉山正明《疾驰的草原征服者》', text: '蒙古高度重视穆斯林斡脱商团与丝路商贸，战火平息后迅速打通了前所未有的欧亚自由贸易网。' },
          ],
        },
        {
          year: 1258,
          site: '巴格达 · 马拉盖',
          headline: '旭烈兀攻克巴格达建伊利汗国，兴建马拉盖天文台汇集波斯、叙利亚与汉人天文学家共测星象',
          coord: [44.37, 33.31],
          perspectives: [
            { lens: '波斯—伊斯兰视角', source: '拉施特《史集》', text: '巴格达虽遭重创，但伊利汗国旋即以大不里士为都成为波斯文化、细密画与天文学的新巅峰。' },
            { lens: '东西交流视角', source: '《元史·郭侃传》/ 马拉盖天文台档案', text: '中国工程师参与西亚攻城，而马拉盖天文台则汇集了波斯、叙利亚与中国天文学家傅孟质共同观测星象。' },
          ],
        },
      ],
    },

    yuan: {
      title: '蒙古四大汗国 · 欧亚大联通',
      badge: '四大汗国',
      summary:
        '13—14世纪是“蒙古和平”（Pax Mongolica）下的欧亚超级互联时代：大元、伊利汗国、察合台汗国、金帐汗国横跨欧亚，与马穆鲁克、德里苏丹国、满者伯夷、镰仓幕府共同构成海陆交织的世界贸易与科学交流网络。',
      extraSettlements: [
        { name: '大不里士', modern: '伊朗大不里士', coord: [46.29, 38.08], rank: 'capital' },
        { name: '萨莱', modern: '俄罗斯阿斯特拉罕北', coord: [47.2, 47.2], rank: 'capital' },
        { name: '阿力麻里', modern: '中国新疆霍城', coord: [80.6, 44.2], rank: 'capital' },
        { name: '撒马尔罕', modern: '乌兹别克斯坦撒马尔罕', coord: [66.96, 39.65], rank: 'major' },
        { name: '德里', modern: '印度德里', coord: [77.21, 28.61], rank: 'capital' },
        { name: '开罗', modern: '埃及开罗', coord: [31.24, 30.04], rank: 'capital' },
        { name: '霍尔木兹', modern: '伊朗霍尔木兹', coord: [56.45, 27.07], rank: 'major' },
        { name: '卡利卡特', modern: '印度科泽科德', coord: [75.78, 11.25], rank: 'major' },
        { name: '满者伯夷', modern: '印尼东爪哇特罗乌兰', coord: [112.38, -7.55], rank: 'capital' },
        { name: '镰仓', modern: '日本镰仓', coord: [139.55, 35.32], rank: 'capital' },
      ],
      extraMilestones: [
        {
          year: 1267,
          site: '大都（北京）',
          headline: '波斯天文学家扎马鲁丁携地球仪与七件西域仪象入元，创立回回司天监并主持编绘彩色世界舆图',
          coord: [116.4, 39.9],
          perspectives: [
            { lens: '科学史真相', source: '《元史·天文志》/ 钮卫星', text: '伊斯兰世界的球面三角、精密观测仪器与《回回历法》直接推动郭守敬《授时历》诞生，并沿用至明清钦天监。' },
            { lens: '双向互动视角', source: '伊利汗国—元朝使节档案', text: '科技并非单向“四大发明西传”，13世纪波斯—阿拉伯的医学（《回回药方》）、天文与青花钴料大规模东传中国。' },
          ],
        },
        {
          year: 1273,
          site: '襄阳',
          headline: '伊利汗国工匠阿老瓦丁与亦思马因东来造“回回炮”（配重投石机），一举攻破僵持五年的襄樊防线',
          coord: [112.14, 32.01],
          perspectives: [
            { lens: '军事技术史', source: '《元史·亦思马因传》', text: '西亚机械工程技术跨越万里直接改变了东亚宋元战争的胜负天平。' },
          ],
        },
        {
          year: 1307,
          site: '大不里士',
          headline: '伊利汗国宰相拉施特在大不里士编成《史集》，延请汉、蒙、波斯、印度与法兰克学者共撰首部全球史',
          coord: [46.29, 38.08],
          perspectives: [
            { lens: '世界史学里程碑', source: '拉施特《史集》', text: '早于欧洲启蒙时代数百年，在大不里士实现了突破单一文明中心论的跨欧亚史学书写。' },
          ],
        },
        {
          year: 1345,
          site: '泉州（刺桐港）',
          headline: '摩洛哥法学家伊本·白图泰经开罗、巴格达、德里抵刺桐港（泉州），详记印度洋—中国海伊斯兰海贸网',
          coord: [118.6, 24.9],
          perspectives: [
            { lens: '阿拉伯游记视角', source: '《伊本·白图泰游记》', text: '呈现出一个由伊斯兰海商、波斯文通用语与东亚瓷器丝绸共同编织的印度洋—中国海大市场。' },
          ],
        },
      ],
    },
  };

  for (const dyn of DYNS) {
    const up = ERA_UPGRADES[dyn.key];
    if (!up) continue;
    dyn.title = up.title;
    dyn.badge = up.badge;
    dyn.summary = up.summary;

    // Append Pan-Asian settlements without duplicating existing ones
    const existingSettle = new Set((dyn.settlements || []).map((s) => s.name));
    dyn.settlements = dyn.settlements || [];
    for (const s of up.extraSettlements || []) {
      if (!existingSettle.has(s.name)) {
        dyn.settlements.push(s);
        existingSettle.add(s.name);
      }
    }

    // Merge multi-perspective milestones (enrich existing same-year entries or insert chronologically)
    dyn.milestones = dyn.milestones || [];
    for (const em of up.extraMilestones || []) {
      const same = dyn.milestones.find((m) => m.year === em.year && String(m.headline || '').slice(0, 4) === em.headline.slice(0, 4));
      if (same) {
        same.headline = em.headline;
        same.site = em.site || same.site;
        same.perspectives = em.perspectives;
      } else {
        dyn.milestones.push(em);
      }
    }
    dyn.milestones.sort((a, b) => a.year - b.year);
  }

  // 2. Cross-Asian Corridors (Treaty/Tribute Financial Flows & Eurasian Exchange Networks)
  const EXTRA_CORRIDORS = [
    {
      name: '澶渊岁币与榷场走廊',
      kind: 'silk',
      span: [1005, 1125],
      segments: [[
        [114.35, 34.79], [115.03, 35.76], [116.1, 38.2], [116.4, 39.9], [119.3, 43.9]
      ]],
    },
    {
      name: '欧亚蒙古驿站干道（站赤 Yam）',
      kind: 'silk',
      span: [1220, 1368],
      segments: [[
        [116.4, 39.9], [111.7, 40.8], [102.83, 47.2], [89.2, 43.0], [80.6, 44.2],
        [75.25, 42.75], [66.96, 39.65], [59.6, 36.3], [51.4, 35.7], [46.29, 38.08]
      ]],
    },
    {
      name: '印度洋—波斯湾青花瓷与香料海路',
      kind: 'sea',
      span: [960, 1368],
      segments: [[
        [118.6, 24.9], [113.26, 23.13], [109.2, 12.2], [104.75, -2.99], [100.3, 5.4],
        [80.2, 6.0], [75.78, 11.25], [67.0, 24.8], [56.45, 27.07], [48.5, 30.0]
      ]],
    },
  ];
  for (const c of EXTRA_CORRIDORS) {
    if (!CORRIDORS.some((x) => x.name === c.name)) {
      CORRIDORS.push(c);
    }
  }

  // 3. First-Class Polity Profiles for Asian Peer Empires
  const EXTRA_PROFILES = [
    {
      id: 'buyid',
      nameZh: '白益王朝（布韦希）',
      nameEn: 'Buyid (Buwayhid) Emirates',
      titles: ['白益王朝（布韦希）', '白益王朝'],
      span: [934, 1062],
      capitalsZh: '设拉子 · 雷伊 · 巴格达',
      capitalsEn: 'Shiraz · Rayy · Baghdad',
      summaryZh: '起源于里海南岸德莱木的波斯什叶派王朝，945年入主巴格达挟持阿拔斯哈里发，开启波斯语言文化复兴（菲尔多西《列王纪》时代）与伊斯兰科学繁荣。',
      summaryEn: 'Persian Shia confederation from Daylam that took Baghdad in 945, sponsoring the Iranian Intermezzo and classical Islamic science.',
    },
    {
      id: 'seljuk',
      nameZh: '大塞尔柱帝国',
      nameEn: 'Great Seljuk Empire',
      titles: ['大塞尔柱帝国', '塞尔柱帝国'],
      span: [1037, 1194],
      capitalsZh: '内沙布尔 · 雷伊 · 伊斯法罕 · 梅尔夫',
      capitalsEn: 'Nishapur · Rayy · Isfahan · Merv',
      summaryZh: '乌古斯突厥人建立的横跨中亚、伊朗、两河与小亚细亚的大帝国，融合突厥军事传统与波斯文官制度，兴办尼扎米亚学院，奠定此后数百年突厥—波斯伊斯兰文明范式。',
      summaryEn: 'Turko-Persian Sunni empire stretching from Central Asia to Anatolia, fusing Turkic military rule with Persian administration and scholarship.',
    },
    {
      id: 'ghaznavid',
      nameZh: '伽色尼王朝',
      nameEn: 'Ghaznavid Empire',
      titles: ['伽色尼王朝'],
      span: [977, 1186],
      capitalsZh: '伽色尼 · 拉合尔',
      capitalsEn: 'Ghazna · Lahore',
      summaryZh: '突厥马穆鲁克建立的波斯化帝国，鼎盛期横跨阿富汗、呼罗珊与印度河流域，宫廷庇护比鲁尼、菲尔多西等大学者，打通中亚伊斯兰世界与印度次大陆的深度互动。',
      summaryEn: 'Persianate Turkic empire centered in Ghazna and Lahore, patron of Al-Biruni and Ferdowsi.',
    },
    {
      id: 'karakhanid',
      nameZh: '喀喇汗国',
      nameEn: 'Kara-Khanid Khanate',
      titles: ['喀喇汗国', '喀喇汗王朝'],
      span: [840, 1212],
      capitalsZh: '巴拉沙衮 · 喀什噶尔 · 撒马尔罕',
      capitalsEn: 'Balasagun · Kashgar · Samarkand',
      summaryZh: '中亚首个集体皈依伊斯兰教的突厥汗国，统治天山南北与河中绿洲，诞生了《突厥语大词典》（麻赫穆德·喀什噶里）与《福乐智慧》两部突厥文化不朽经典。',
      summaryEn: 'First major Turkic Islamic khanate across Transoxiana and Kashgar, birthplace of the Diwan Lughat al-Turk.',
    },
    {
      id: 'qarakhitai',
      nameZh: '西辽（喀喇契丹）',
      nameEn: 'Qara Khitai (Western Liao)',
      titles: ['西辽（喀喇契丹）', '西辽'],
      span: [1124, 1218],
      capitalsZh: '虎思斡耳朵（巴拉沙衮）',
      capitalsEn: 'Balasagun (Husi Ordo)',
      summaryZh: '契丹皇族耶律大石西迁中亚建立的跨文明帝国，1141年卡特万之战击败塞尔柱苏丹，实行宗教宽容与契丹—伊斯兰双轨治理，使“契丹”（Cathay/Китай）成为欧亚对中国与北方的代称。',
      summaryEn: 'Khitan-led Central Asian empire founded by Yelü Dashi, famous for religious tolerance and its 1141 victory at Qatwan.',
    },
    {
      id: 'khwarazm',
      nameZh: '花剌子模帝国',
      nameEn: 'Khwarazmian Empire',
      titles: ['花剌子模帝国', '花剌子模'],
      span: [1077, 1231],
      capitalsZh: '玉龙杰赤 · 撒马尔罕',
      capitalsEn: 'Gurganj · Samarkand',
      summaryZh: '兴起于咸海南岸阿姆河三角洲的突厥—波斯帝国，13世纪初取代塞尔柱与西辽称雄中亚与伊朗，1219—1221年在成吉思汗西征中覆灭。',
      summaryEn: 'Turko-Persian empire of Transoxiana and Iran that fell to Genghis Khan in 1219–1221.',
    },
    {
      id: 'delhi',
      nameZh: '德里苏丹国',
      nameEn: 'Delhi Sultanate',
      titles: ['德里苏丹国', '古尔王朝 / 德里苏丹国'],
      span: [1206, 1526],
      capitalsZh: '德里',
      capitalsEn: 'Delhi',
      summaryZh: '历经奴隶、卡尔吉、图格鲁克等五朝的南亚伊斯兰大帝国，成功抵御察合台汗国多次入侵，吸纳大批中亚与波斯流亡学者，孕育出灿烂的印波建筑、乌尔都语与印度洋贸易网。',
      summaryEn: 'Major Indo-Islamic sultanate spanning northern India, a sanctuary for Persianate scholars and bulwark against Mongol incursions.',
    },
    {
      id: 'ilkhanate',
      nameZh: '伊利汗国',
      nameEn: 'Ilkhanate',
      titles: ['伊利汗国'],
      span: [1256, 1335],
      capitalsZh: '马拉盖 · 大不里士 · 苏丹尼耶',
      capitalsEn: 'Maragheh · Tabriz · Soltaniyeh',
      summaryZh: '旭烈兀在伊朗、两河与高加索建立的蒙古汗国，与元朝保持密切宗藩与海陆使节往来；马拉盖天文台、拉施特《史集》与波斯细密画在此达到巅峰。',
      summaryEn: 'Mongol khanate of Iran and Mesopotamia, close ally of Yuan China and patron of Maragheh Observatory and Rashid al-Din.',
    },
    {
      id: 'chagatai',
      nameZh: '察合台汗国',
      nameEn: 'Chagatai Khanate',
      titles: ['察合台汗国'],
      span: [1225, 1347],
      capitalsZh: '阿力麻里 · 撒马尔罕',
      capitalsEn: 'Almaliq · Samarkand',
      summaryZh: '成吉思汗次子察合台封地演变而来的内亚大汗国，扼守天山与河中丝路中枢，后期演变为西察合台（帖木儿帝国前身）与东察合台（蒙兀儿斯坦）。',
      summaryEn: 'Inner Asian Mongol khanate spanning Transoxiana and the Tarim Basin, precursor to the Timurid Empire.',
    },
    {
      id: 'goldenhorde',
      nameZh: '金帐汗国（钦察汗国）',
      nameEn: 'Golden Horde (Ulus of Jochi)',
      titles: ['金帐汗国', '钦察汗国联盟', '钦察诸汗国'],
      span: [1242, 1502],
      capitalsZh: '萨莱',
      capitalsEn: 'Sarai',
      summaryZh: '术赤长子拔都建立的欧亚西北部大汗国，统治钦察草原、伏尔加河流域与罗斯诸公国，依托克里米亚港口与马穆鲁克、热那亚维系欧亚北线商路。',
      summaryEn: 'Westernmost Mongol khanate ruling the Kipchak Steppe and Volga basin from Sarai.',
    },
    {
      id: 'mamluk',
      nameZh: '马穆鲁克苏丹国',
      nameEn: 'Mamluk Sultanate',
      titles: ['马穆鲁克苏丹国', '法蒂玛哈里发国', '阿尤布王朝'],
      span: [1250, 1517],
      capitalsZh: '开罗 · 大马士革',
      capitalsEn: 'Cairo · Damascus',
      summaryZh: '钦察突厥与切尔克斯军奴将领在埃及、叙利亚与汉志建立的强盛苏丹国，1260年艾因贾鲁特战役首次正面击败蒙古军，扼守红海—地中海香料贸易动脉。',
      summaryEn: 'Cairo-based sultanate that halted Mongol expansion at Ain Jalut (1260) and controlled the Red Sea spice trade.',
    },
    {
      id: 'srivijaya',
      nameZh: '室利佛逝（三佛齐）',
      nameEn: 'Srivijaya Empire',
      titles: ['室利佛逝（三佛齐）', '三佛齐'],
      span: [650, 1377],
      capitalsZh: '巨港（巴邻旁）',
      capitalsEn: 'Palembang',
      summaryZh: '以苏门答腊为中心扼守马六甲与巽他海峡的马来海洋帝国，既是宋元时期连接东亚、印度与波斯湾的海上贸易枢纽，也是东南亚大乘佛教的重要译经中心。',
      summaryEn: 'Maritime Malay thalassocracy controlling the Strait of Malacca and a major center of Buddhist learning.',
    },
    {
      id: 'khmer',
      nameZh: '高棉帝国（吴哥）',
      nameEn: 'Khmer Empire (Angkor)',
      titles: ['高棉帝国（吴哥）', '高棉（真腊）'],
      span: [802, 1431],
      capitalsZh: '吴哥',
      capitalsEn: 'Angkor',
      summaryZh: '中南半岛最宏伟的古典水利与建筑帝国，吴哥窟与巴戎寺享誉世界；元朝使臣周达观《真腊风土记》留下了关于13世纪末吴哥社会最珍贵的目击记录。',
      summaryEn: 'Hydraulic empire of mainland Southeast Asia centered at Angkor, vividly documented by Zhou Daguan in 1296.',
    },
    {
      id: 'chola',
      nameZh: '朱罗王朝（注辇）',
      nameEn: 'Chola Empire',
      titles: ['朱罗王朝'],
      span: [848, 1279],
      capitalsZh: '坦焦尔 · 甘盖孔达朱罗普拉姆',
      capitalsEn: 'Thanjavur · Gangaikonda Cholapuram',
      summaryZh: '南印度泰米尔海洋强权，11世纪初以庞大舰队横扫锡兰与马来半岛，派遣大型使团与商帮直通北宋泉州、广州，在南洋留下深远的印度教与青铜艺术印记。',
      summaryEn: 'Tamil maritime power of South India that projected naval influence across Sri Lanka and Southeast Asia.',
    },
  ];

  LORE.POLITY_PROFILES = LORE.POLITY_PROFILES || [];
  const existingProfileIds = new Set(LORE.POLITY_PROFILES.map((p) => p.id));
  for (const prof of EXTRA_PROFILES) {
    if (!existingProfileIds.has(prof.id)) {
      LORE.POLITY_PROFILES.push(prof);
    }
  }
})();
