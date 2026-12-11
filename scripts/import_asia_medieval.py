#!/usr/bin/env python3
"""Import full-Asia 10th-14th century polities from aourednik/historical-basemaps (GPL-3.0)
into data/atlas/{beisong,nansong,yuan}/*.geojson and promote major Asian regimes to peer status.

Usage:
  python3 scripts/import_asia_medieval.py --hbm D:/hermes/profiles/mia/cache/scratch/hbm
  node scripts/build_atlas.js
"""
import argparse
import glob
import json
import math
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS_DIR = os.path.join(ROOT, 'data', 'atlas')

# Clip box matching the full-Asia Albers canvas with generous bleed
CLIP_W, CLIP_E, CLIP_S, CLIP_N = 20.0, 148.0, -12.0, 60.0


def _clip_edge(poly, inside_fn, intersect_fn):
  if not poly:
    return []
  out = []
  prev = poly[-1]
  prev_in = inside_fn(prev)
  for cur in poly:
    cur_in = inside_fn(cur)
    if cur_in:
      if not prev_in:
        out.append(intersect_fn(prev, cur))
      out.append(cur)
    elif prev_in:
      out.append(intersect_fn(prev, cur))
    prev = cur
    prev_in = cur_in
  return out


def clip_ring(ring):
  pts = [(float(p[0]), float(p[1])) for p in ring]
  if len(pts) >= 2 and pts[0] == pts[-1]:
    pts = pts[:-1]
  if len(pts) < 3:
    return []

  def lerp_x(a, b, x):
    t = (x - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0.0
    return (x, a[1] + t * (b[1] - a[1]))

  def lerp_y(a, b, y):
    t = (y - a[1]) / (b[1] - a[1]) if b[1] != a[1] else 0.0
    return (a[0] + t * (b[0] - a[0]), y)

  pts = _clip_edge(pts, lambda p: p[0] >= CLIP_W, lambda a, b: lerp_x(a, b, CLIP_W))
  pts = _clip_edge(pts, lambda p: p[0] <= CLIP_E, lambda a, b: lerp_x(a, b, CLIP_E))
  pts = _clip_edge(pts, lambda p: p[1] >= CLIP_S, lambda a, b: lerp_y(a, b, CLIP_S))
  pts = _clip_edge(pts, lambda p: p[1] <= CLIP_N, lambda a, b: lerp_y(a, b, CLIP_N))
  if len(pts) < 3:
    return []

  # Round to 0.01 deg and deduplicate consecutive identical points
  cleaned = []
  for x, y in pts:
    rx, ry = round(x, 2), round(y, 2)
    if not cleaned or cleaned[-1] != [rx, ry]:
      cleaned.append([rx, ry])
  if len(cleaned) < 3:
    return []
  if cleaned[0] != cleaned[-1]:
    cleaned.append(cleaned[0])
  if len(cleaned) < 4:
    return []
  return cleaned


def ring_area(ring):
  a = 0.0
  for i in range(len(ring) - 1):
    a += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
  return abs(a) * 0.5


def ring_centroid(ring):
  n = len(ring) - 1
  if n <= 0:
    return [85.0, 30.0]
  sx = sum(p[0] for p in ring[:-1]) / n
  sy = sum(p[1] for p in ring[:-1]) / n
  return [round(sx, 2), round(sy, 2)]


def extract_hbm_geometry(hbm_gj, match_names, min_area=0.15):
  """Extract, clip, and merge polygons matching any name in match_names."""
  polys = []
  for feat in hbm_gj.get('features', []):
    nm = (feat.get('properties') or {}).get('NAME')
    if nm not in match_names:
      continue
    g = feat.get('geometry') or {}
    gtype = g.get('type')
    raw_polys = []
    if gtype == 'Polygon':
      raw_polys = [g['coordinates']]
    elif gtype == 'MultiPolygon':
      raw_polys = g['coordinates']
    for poly in raw_polys:
      if not poly:
        continue
      outer = clip_ring(poly[0])
      if not outer or ring_area(outer) < min_area:
        continue
      rings = [outer]
      for hole in poly[1:]:
        h = clip_ring(hole)
        if h and ring_area(h) >= min_area:
          rings.append(h)
      polys.append(rings)

  if not polys:
    return None, None
  # Largest polygon determines anchor
  best = max(polys, key=lambda p: ring_area(p[0]))
  anchor = ring_centroid(best[0])
  if len(polys) == 1:
    return {'type': 'Polygon', 'coordinates': polys[0]}, anchor
  return {'type': 'MultiPolygon', 'coordinates': polys}, anchor


def load_hbm(hbm_dir, year):
  path = os.path.join(hbm_dir, f'world_{year}.geojson')
  if not os.path.exists(path):
    os.makedirs(hbm_dir, exist_ok=True)
    url = f'https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{year}.geojson'
    req = urllib.request.Request(url, headers={'User-Agent': 'AsiaHistoryMap/1.0'})
    with urllib.request.urlopen(req, timeout=30) as resp:
      with open(path, 'wb') as f:
        f.write(resp.read())
  with open(path, encoding='utf-8') as f:
    return json.load(f)


# Curated harmonious parchment-atlas palette for equal-status Asian regimes
PEER_PROMOTIONS = {
    '吐蕃诸部': ('#9d5a3c', 'peer'),
    '吐蕃（总制院辖）': ('#9d5a3c', 'peer'),
    '大理': ('#3b7a75', 'peer'),
    '大理~beisong': ('#3b7a75', 'peer'),
    '西辽': ('#6e5796', 'nomad'),
    '喀喇汗王朝': ('#5b7c54', 'peer'),
    '高丽': ('#4e7496', 'peer'),
    '大越（安南）': ('#4a8268', 'peer'),
    '安南': ('#4a8268', 'peer'),
    '日本（平安）': ('#b26878', 'peer'),
    '日本（镰仓幕府）': ('#b26878', 'peer'),
    '高昌回鹘': ('#a67c37', 'peer'),
    '归义军 · 甘州回鹘': ('#b08543', 'peer'),
    '素可泰': ('#6d8b58', 'peer'),
    '蒲甘': ('#9e7348', 'peer'),
}

# Full-Asia HBM imports per historical epoch
# Each spec: (feature_id, title, tint, role, hbm_names, override_anchor)
EPOCH_SPECS = {
    1000: [
        ('白益王朝', '白益王朝（布韦希）', '#3b738c', 'peer', {'Buwayhid Emirates', 'Buyid Emirate'}, [51.5, 32.5]),
        ('伽色尼王朝', '伽色尼王朝', '#7d5a8a', 'peer', {'Ghaznavid Emirate'}, [66.5, 33.5]),
        ('法蒂玛哈里发国', '法蒂玛哈里发国', '#2e7d5b', 'peer', {'Fatimid Caliphate'}, [35.5, 29.0]),
        ('拜占庭帝国', '拜占庭帝国', '#8c3f58', 'peer', {'Byzantine Empire'}, [32.5, 39.2]),
        ('基马克—钦察', '基马克—钦察汗国', '#8a7a42', 'nomad', {'Kimek-Kipchak khaganate'}, [72.0, 50.5]),
        ('朱罗王朝', '朱罗王朝', '#c46a33', 'peer', {'Chola Empire'}, [78.8, 11.2]),
        ('遮娄其王朝', '遮娄其王朝', '#a85d44', 'peer', {'Chalukya Empire'}, [76.5, 16.5]),
        ('波罗王朝', '波罗王朝', '#5f7d4e', 'peer', {'Palas'}, [86.5, 24.5]),
        ('普腊蒂哈腊', '普拉蒂哈拉王朝', '#b3833e', 'peer', {'Pratiharas'}, [76.0, 26.5]),
        ('高棉（真腊）', '高棉帝国（吴哥）', '#4f8273', 'peer', {'Khmer Empire'}, [104.2, 13.5]),
        ('三佛齐', '室利佛逝（三佛齐）', '#3c7a89', 'peer', {'Srivijaya Empire'}, [103.5, -1.5]),
    ],
    1100: [
        ('塞尔柱帝国', '大塞尔柱帝国', '#34758a', 'peer', {'Seljuk Empire'}, [53.0, 33.5]),
        ('喀喇汗王朝', '喀喇汗国', '#5b7c54', 'peer', {'Karkhanids'}, [73.5, 41.2]),
        ('伽色尼王朝', '伽色尼王朝', '#7d5a8a', 'peer', {'Ghaznavid Emirate'}, [68.5, 32.5]),
        ('钦察汗国联盟', '钦察汗国联盟', '#8a7a42', 'nomad', {'Cuman-Kipchak confederation'}, [62.0, 48.5]),
        ('法蒂玛哈里发国', '法蒂玛哈里发国', '#2e7d5b', 'peer', {'Fatimid Caliphate'}, [33.5, 27.5]),
        ('拜占庭帝国', '拜占庭帝国', '#8c3f58', 'peer', {'Byzantine Empire'}, [29.5, 40.0]),
        ('朱罗王朝', '朱罗王朝', '#c46a33', 'peer', {'Cholas'}, [78.8, 11.2]),
        ('西遮娄其', '西遮娄其王朝', '#a85d44', 'peer', {'Western Chalukyas'}, [76.5, 16.5]),
        ('高棉（真腊）', '高棉帝国（吴哥）', '#4f8273', 'peer', {'Khmer Empire'}, [104.2, 13.5]),
        ('三佛齐', '室利佛逝（三佛齐）', '#3c7a89', 'peer', {'Srivijaya Empire'}, [103.5, -1.5]),
    ],
    1200: [
        ('花剌子模', '花剌子模帝国', '#3a7a80', 'peer', {'Khwarazmian dynasty'}, [58.5, 37.5]),
        ('西辽', '西辽（喀喇契丹）', '#6e5796', 'nomad', {'Kara Khitai Khaganate'}, [76.5, 42.5]),
        ('德里苏丹国', '古尔王朝 / 德里苏丹国', '#b86835', 'peer', {'Sultanate of Delhi'}, [75.5, 27.5]),
        ('钦察诸汗国', '钦察诸汗国', '#8a7a42', 'nomad', {'Cuman Khanates'}, [55.0, 48.0]),
        ('阿尤布王朝', '阿尤布王朝', '#2e7d5b', 'peer', {'Fatimid Caliphate'}, [35.5, 29.5]),
        ('拜占庭帝国', '拜占庭帝国', '#8c3f58', 'peer', {'Byzantine Empire'}, [29.5, 40.0]),
        ('朱罗王朝', '朱罗王朝', '#c46a33', 'peer', {'Chola Empire'}, [78.8, 11.2]),
        ('高棉（真腊）', '高棉帝国（吴哥）', '#4f8273', 'peer', {'Khmer Empire'}, [104.2, 13.5]),
        ('三佛齐', '室利佛逝（三佛齐）', '#3c7a89', 'peer', {'Srivijaya Empire'}, [103.5, -1.5]),
    ],
    1279: [
        ('伊利汗国', '伊利汗国', '#3b738c', 'peer', {'Ilkhanate'}, [51.5, 33.5]),
        ('察合台汗国', '察合台汗国', '#6b804a', 'nomad', {'Chagatai Khanate'}, [75.5, 41.5]),
        ('金帐汗国', '金帐汗国', '#9c7838', 'nomad', {'Khanate of the Golden Horde'}, [52.0, 49.0]),
        ('马穆鲁克苏丹国', '马穆鲁克苏丹国', '#2e7d5b', 'peer', {'Mamluke Sultanate'}, [35.5, 29.0]),
        ('德里苏丹国', '德里苏丹国', '#c46a33', 'peer', {'Sultanate of Delhi'}, [77.5, 26.5]),
        ('罗姆苏丹国', '罗姆苏丹国', '#7d5a8a', 'peer', {'Seljuk Caliphate'}, [34.5, 39.0]),
        ('拜占庭帝国', '拜占庭帝国', '#8c3f58', 'peer', {'Byzantine Empire'}, [28.0, 40.5]),
        ('高棉（真腊）', '高棉帝国', '#4f8273', 'peer', {'Khmer Empire'}, [104.2, 13.5]),
        ('三佛齐', '室利佛逝（三佛齐）', '#3c7a89', 'peer', {'Srivijaya Empire'}, [102.5, -1.2]),
        ('满者伯夷', '谏义里 / 满者伯夷', '#a85d44', 'peer', {'Kediri'}, [112.0, -7.5]),
    ],
}


def build_feature_dict(hbm_gj, specs):
  out = {}
  for fid, title, tint, role, names, ov_anchor in specs:
    geom, anchor = extract_hbm_geometry(hbm_gj, names)
    if not geom:
      print(f'  WARN: no geometry found for {fid} ({names})')
      continue
    out[fid] = {
        'type': 'Feature',
        'id': fid,
        'properties': {
            'title': title,
            'tint': tint,
            'role': role,
            'anchor': ov_anchor or anchor,
        },
        'geometry': geom,
    }
  return out


def upsert_features(geojson_path, new_feats, remove_ids=()):
  with open(geojson_path, encoding='utf-8') as f:
    data = json.load(f)

  # 1. Promote existing East Asian peer features in this file
  for feat in data.get('features', []):
    fid = feat.get('id')
    if fid in PEER_PROMOTIONS:
      tint, role = PEER_PROMOTIONS[fid]
      props = feat.setdefault('properties', {})
      if not props.get('tint') or props.get('role') == 'neighbor':
        props['tint'] = tint
        props['role'] = role

  # 2. Replace or append imported full-Asia features
  existing_by_id = {feat['id']: idx for idx, feat in enumerate(data.get('features', []))}
  for fid, feat in new_feats.items():
    if fid in existing_by_id:
      data['features'][existing_by_id[fid]] = feat
    else:
      data['features'].append(feat)

  # 3. Update snapshot.polities list to include all new_feats and drop obsolete stubs
  pols = list(data['snapshot'].get('polities', []))
  rm_set = set(remove_ids)
  pols = [p for p in pols if p.split('/')[-1] not in rm_set]

  existing_bare = {p.split('/')[-1]: i for i, p in enumerate(pols)}
  for fid in new_feats:
    if fid in existing_bare:
      pols[existing_bare[fid]] = fid
    else:
      pols.append(fid)

  data['snapshot']['polities'] = pols
  with open(geojson_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write('\n')


def wire_refs(geojson_path, ref_snap, ref_ids, remove_ids=()):
  with open(geojson_path, encoding='utf-8') as f:
    data = json.load(f)

  # Promote any local peer features too
  for feat in data.get('features', []):
    fid = feat.get('id')
    if fid in PEER_PROMOTIONS:
      tint, role = PEER_PROMOTIONS[fid]
      props = feat.setdefault('properties', {})
      if not props.get('tint') or props.get('role') == 'neighbor':
        props['tint'] = tint
        props['role'] = role

  pols = list(data['snapshot'].get('polities', []))
  rm_set = set(remove_ids)
  pols = [p for p in pols if p.split('/')[-1] not in rm_set]

  # Remove local duplicate if we are referencing ref_snap
  local_ids = {feat['id'] for feat in data.get('features', [])}
  existing_bare = {p.split('/')[-1]: i for i, p in enumerate(pols)}
  for fid in ref_ids:
    if fid in local_ids:
      continue
    ref = f'{ref_snap}/{fid}'
    if fid in existing_bare:
      pols[existing_bare[fid]] = ref
    else:
      pols.append(ref)

  data['snapshot']['polities'] = pols
  with open(geojson_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write('\n')


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('--hbm', required=True, help='Directory for cached historical-basemaps GeoJSONs')
  args = ap.parse_args()

  hbm = {y: load_hbm(args.hbm, y) for y in (1000, 1100, 1200, 1279)}
  feats_1000 = build_feature_dict(hbm[1000], EPOCH_SPECS[1000])
  feats_1100 = build_feature_dict(hbm[1100], EPOCH_SPECS[1100])
  feats_1200 = build_feature_dict(hbm[1200], EPOCH_SPECS[1200])
  feats_1279 = build_feature_dict(hbm[1279], EPOCH_SPECS[1279])

  # 1. Northern Song / Liao / Xia / Seljuk / Ghaznavid era (960-1127)
  print('Updating beisong snapshots...')
  upsert_features(
      os.path.join(ATLAS_DIR, 'beisong', 's_beisong_a0.geojson'),
      feats_1000,
      remove_ids=('布韦希王朝',),  # merged into 白益王朝
  )
  for fname in ('s_beisong_a.geojson', 's_beisong_a2.geojson', 's_beisong_a3.geojson',
                's_beisong_a4.geojson', 's_beisong_a5.geojson', 's_beisong_b0.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'beisong', fname),
        's_beisong_a0',
        list(feats_1000.keys()),
        remove_ids=('布韦希王朝',),
    )

  # 1038-1127: Seljuk Empire era
  upsert_features(
      os.path.join(ATLAS_DIR, 'beisong', 's_beisong_b.geojson'),
      feats_1100,
      remove_ids=('布韦希王朝', '白益王朝'),
  )
  for fname in ('s_beisong_b1.geojson', 's_beisong_b2.geojson', 's_beisong_c.geojson', 's_beisong_d.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'beisong', fname),
        's_beisong_b',
        list(feats_1100.keys()),
        remove_ids=('布韦希王朝', '白益王朝'),
    )

  # 2. Southern Song / Jin / Xia / Qara Khitai / Khwarazm / Mongol Rise (1127-1279)
  print('Updating nansong snapshots...')
  upsert_features(
      os.path.join(ATLAS_DIR, 'nansong', 's_nansong_a0.geojson'),
      feats_1100,
  )
  for fname in ('s_nansong_1127.geojson', 's_nansong_1130.geojson', 's_nansong_a.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'nansong', fname),
        's_nansong_a0',
        list(feats_1100.keys()),
    )

  # 1206-1259: Khwarazm / Qara Khitai / Delhi Sultanate / Mongol expansion
  upsert_features(
      os.path.join(ATLAS_DIR, 'nansong', 's_nansong_b0.geojson'),
      feats_1200,
  )
  for fname in ('s_nansong_c.geojson', 's_nansong_d.geojson', 's_nansong_e0.geojson',
                's_nansong_e.geojson', 's_nansong_b.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'nansong', fname),
        's_nansong_b0',
        list(feats_1200.keys()),
    )

  # 3. Yuan / Four Mongol Khanates / Mamluk / Delhi Sultanate (1259-1368)
  print('Updating yuan snapshots...')
  upsert_features(
      os.path.join(ATLAS_DIR, 'yuan', 's_yuan_a.geojson'),
      feats_1279,
  )
  for fname in ('s_yuan.geojson', 's_yuan_1335.geojson', 's_yuan_1351.geojson',
                's_yuan_b.geojson', 's_yuan_c.geojson', 's_yuan_1367.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'yuan', fname),
        's_yuan_a',
        list(feats_1279.keys()),
    )
  # Late Southern Song (1259-1279) also shares the 1279 West/Central Asia layout (Ilkhanate, Mamluk, Delhi)
  for fname in ('s_nansong_1259.geojson', 's_nansong_f.geojson', 's_nansong_g.geojson'):
    wire_refs(
        os.path.join(ATLAS_DIR, 'nansong', fname),
        's_yuan_a',
        list(feats_1279.keys()),
    )

  print('Done updating 10th-14th century GeoJSON snapshots!')


if __name__ == '__main__':
  main()
