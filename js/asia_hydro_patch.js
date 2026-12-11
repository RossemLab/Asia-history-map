/**
 * Full-Asia Hydrography & Macro-Geographic Labels Extension
 * Appends major West, Central, South, and Southeast Asian rivers, inland seas, and relief labels
 * to window.HYDRO_DATA for the Albers Equal-Area Conic Asia canvas (25°E-146°E, 10°S-58°N).
 */
(function () {
  'use strict';
  const H = (window.HYDRO_DATA = window.HYDRO_DATA || { rivers: [], lakes: [], labels: [] });

  const ASIA_RIVERS = [
    {
      name: 'Euphrates',
      rank: 2,
      lines: [[
        [39.5, 39.7], [38.8, 38.4], [38.0, 36.8], [39.0, 35.9], [40.2, 35.3],
        [41.5, 34.4], [43.3, 33.4], [44.4, 32.5], [45.3, 31.3], [46.3, 31.0],
        [47.4, 31.0], [48.5, 30.0]
      ]],
    },
    {
      name: 'Tigris',
      rank: 2,
      lines: [[
        [40.2, 38.3], [41.8, 37.7], [42.6, 37.0], [43.1, 36.3], [43.6, 35.1],
        [43.9, 34.2], [44.4, 33.3], [45.8, 32.5], [46.8, 31.9], [47.4, 31.0]
      ]],
    },
    {
      name: 'Amu Darya (Oxus)',
      rank: 2,
      lines: [[
        [72.5, 37.0], [70.5, 37.5], [68.8, 37.1], [67.3, 37.2], [65.8, 37.8],
        [64.2, 39.0], [62.5, 40.2], [60.8, 41.4], [59.6, 42.6], [59.0, 43.8]
      ]],
    },
    {
      name: 'Syr Darya (Jaxartes)',
      rank: 2,
      lines: [[
        [73.0, 40.9], [71.5, 40.9], [69.6, 40.3], [68.8, 41.1], [67.8, 42.6],
        [66.5, 44.2], [65.4, 44.8], [63.2, 45.6], [61.5, 46.0]
      ]],
    },
    {
      name: 'Indus',
      rank: 1,
      lines: [[
        [81.3, 31.3], [79.0, 32.8], [77.5, 34.1], [75.6, 35.3], [74.4, 35.8],
        [72.9, 35.1], [72.2, 33.9], [71.4, 32.6], [70.8, 30.8], [70.4, 29.0],
        [68.9, 27.7], [68.3, 25.4], [67.5, 24.0]
      ]],
    },
    {
      name: 'Ganges',
      rank: 1,
      lines: [[
        [78.9, 30.9], [78.1, 29.9], [78.3, 28.4], [80.3, 26.5], [81.9, 25.4],
        [83.0, 25.3], [85.1, 25.6], [87.5, 25.2], [88.4, 24.3], [89.8, 23.8],
        [90.6, 22.7]
      ]],
    },
    {
      name: 'Brahmaputra',
      rank: 2,
      lines: [[
        [95.0, 29.6], [95.4, 28.1], [94.8, 27.4], [93.2, 26.6], [91.7, 26.2],
        [89.9, 25.9], [89.7, 24.5], [89.8, 23.8]
      ]],
    },
    {
      name: 'Mekong',
      rank: 2,
      lines: [[
        [100.5, 21.5], [101.0, 20.1], [102.1, 19.9], [102.6, 17.9], [104.8, 17.4],
        [105.6, 15.6], [105.9, 13.9], [105.0, 11.6], [106.3, 9.8]
      ]],
    },
    {
      name: 'Volga',
      rank: 2,
      lines: [[
        [43.8, 56.3], [48.8, 55.8], [49.1, 53.5], [46.0, 51.5], [44.6, 48.7],
        [46.5, 47.4], [48.0, 46.3]
      ]],
    },
  ];

  const ASIA_LAKES = [
    {
      name: 'Caspian Sea',
      rank: 1,
      rings: [[
        [49.8, 46.8], [52.2, 46.7], [53.2, 45.2], [51.2, 44.3], [52.6, 42.5],
        [53.8, 41.2], [53.0, 39.8], [53.9, 37.3], [52.0, 36.7], [49.9, 37.4],
        [48.9, 38.8], [49.8, 40.3], [48.8, 41.6], [47.5, 43.0], [47.2, 44.8],
        [48.2, 46.1], [49.8, 46.8]
      ]],
    },
    {
      name: 'Aral Sea',
      rank: 1,
      rings: [[
        [59.0, 46.3], [61.2, 46.6], [61.7, 45.4], [61.0, 44.0], [59.8, 43.5],
        [58.5, 44.1], [58.3, 45.5], [59.0, 46.3]
      ]],
    },
    {
      name: 'Issyk-Kul',
      rank: 2,
      rings: [[
        [76.2, 42.4], [77.5, 42.7], [78.3, 42.5], [77.7, 42.1], [76.5, 42.2],
        [76.2, 42.4]
      ]],
    },
  ];

  const ASIA_LABELS = [
    { zh: '底格里斯·幼发拉底', en: 'Tigris–Euphrates', coord: [43.2, 33.8], kind: 'river', rot: 28 },
    { zh: '阿姆河（乌浒水）', en: 'Amu Darya (Oxus)', coord: [63.5, 39.4], kind: 'river', rot: 30 },
    { zh: '锡尔河（药杀水）', en: 'Syr Darya', coord: [66.8, 44.0], kind: 'river', rot: 22 },
    { zh: '印度河', en: 'Indus R.', coord: [70.2, 29.8], kind: 'trunk', rot: -62 },
    { zh: '恒 河', en: 'Ganges R.', coord: [83.2, 25.8], kind: 'trunk', rot: 16 },
    { zh: '湄公河', en: 'Mekong R.', coord: [105.2, 15.2], kind: 'river', rot: 72 },
    { zh: '伏尔加河', en: 'Volga R.', coord: [46.3, 50.8], kind: 'river', rot: -55 },
    { zh: '里 海', en: 'Caspian Sea', coord: [50.8, 41.8], kind: 'lake', rot: 0 },
    { zh: '咸 海', en: 'Aral Sea', coord: [59.9, 45.1], kind: 'lake', rot: 0 },
    { zh: '波斯高原', en: 'Iranian Plateau', coord: [54.0, 32.8], kind: 'range', rot: 0 },
    { zh: '扎格罗斯山脉', en: 'Zagros Mts.', coord: [48.2, 33.2], kind: 'range', rot: 40 },
    { zh: '帕米尔高原', en: 'Pamir Knot', coord: [73.0, 38.5], kind: 'range', rot: 0 },
    { zh: '兴都库什山', en: 'Hindu Kush', coord: [69.0, 35.5], kind: 'range', rot: -20 },
    { zh: '喜马拉雅山脉', en: 'Himalayas', coord: [85.5, 28.5], kind: 'range', rot: 14 },
    { zh: '钦察草原', en: 'Kipchak Steppe', coord: [60.0, 49.5], kind: 'desert', rot: 0 },
    { zh: '阿拉伯沙漠', en: 'Arabian Desert', coord: [45.0, 23.5], kind: 'desert', rot: 0 },
    { zh: '德干高原', en: 'Deccan Plateau', coord: [77.5, 16.5], kind: 'range', rot: 0 },
  ];

  H.rivers = (H.rivers || []).concat(ASIA_RIVERS);
  H.lakes = (H.lakes || []).concat(ASIA_LAKES);
  H.labels = (H.labels || []).concat(ASIA_LABELS);
})();
