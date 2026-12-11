#!/usr/bin/env python3
"""Enforce strict zero-overlap jigsaw-puzzle topology across all 10th-14th century snapshots
in data/atlas/{beisong,nansong,yuan}/*.geojson using Shapely/GEOS boolean difference on a 0.01° grid.

Usage:
  uv run --with shapely python scripts/fix_asia_jigsaw.py
  node scripts/build_atlas.js
"""
import glob
import json
import os

from shapely import make_valid, set_precision
from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS_DIR = os.path.join(ROOT, 'data', 'atlas')
TARGET_GROUPS = ('beisong', 'nansong', 'yuan')

# Obsolete legacy stubs superseded by full-Asia imports in specific snapshots
DROP_STUBS = {
    's_nansong_1259': {'钦察', '蒙古属地', '蒙古属地~2'},
    's_nansong_f': {'钦察', '蒙古属地', '蒙古属地~2'},
    's_nansong_g': {'钦察', '蒙古属地', '蒙古属地~2'},
    's_nansong_b0': {'钦察'},
    's_nansong_c': {'钦察'},
    's_nansong_d': {'钦察'},
    's_nansong_e0': {'钦察'},
    's_nansong_e': {'钦察'},
    's_nansong_b': {'钦察'},
    's_beisong_b': {'基马克—钦察', '佩切涅格汗国'},
    's_beisong_b1': {'基马克—钦察', '佩切涅格汗国'},
    's_beisong_b2': {'基马克—钦察', '佩切涅格汗国'},
    's_beisong_c': {'基马克—钦察', '佩切涅格汗国'},
    's_beisong_d': {'基马克—钦察', '佩切涅格汗国'},
}

TIER_0_CORE = {
    '宋', '南宋', '辽', '金', '西夏', '元', '大蒙古国', '伪齐', '齐',
    '北汉', '南唐', '吴越', '后蜀', '南汉', '清源军', '党项（定难军）',
    '大理', '大理~beisong', '吐蕃诸部', '吐蕃（总制院辖）',
    '高昌回鹘', '归义军 · 甘州回鹘', '高丽', '大越（安南）', '安南',
    '日本（平安）', '日本（镰仓幕府）', '天完', '汉', '吴', '周', '夏', '宋（韩林儿）',
}

TIER_1_EMPIRES = {
    '察合台汗国', '伊利汗国', '金帐汗国', '大塞尔柱帝国', '塞尔柱帝国',
    '花剌子模', '西辽', '喀喇汗王朝', '伽色尼王朝', '白益王朝',
    '德里苏丹国', '马穆鲁克苏丹国', '阿尤布王朝', '法蒂玛哈里发国',
    '罗姆苏丹国', '拜占庭帝国', '朱罗王朝', '遮娄其王朝', '西遮娄其',
    '波罗王朝', '普腊蒂哈腊', '高棉（真腊）', '三佛齐', '满者伯夷',
    '素可泰', '蒲甘',
}

TIER_2_STEPPE = {
    '钦察汗国联盟', '钦察诸汗国', '基马克—钦察', '蒙古诸部',
}


def priority_of(fid, props):
  if fid in TIER_0_CORE:
    return (0, fid)
  if fid in TIER_1_EMPIRES:
    return (1, fid)
  if fid in TIER_2_STEPPE:
    return (2, fid)
  role = (props or {}).get('role', 'neighbor')
  if role in ('main', 'rival', 'protectorate'):
    return (0, fid)
  if role in ('peer', 'nomad'):
    return (1, fid)
  return (3, fid)


def extract_polygonal(geom, min_area=0.06):
  if geom is None or geom.is_empty:
    return None
  geom = make_valid(geom)
  polys = []
  if isinstance(geom, Polygon):
    if geom.area >= min_area:
      polys.append(geom)
  elif isinstance(geom, MultiPolygon):
    for p in geom.geoms:
      if p.area >= min_area:
        polys.append(p)
  else:
    for g in getattr(geom, 'geoms', []):
      if isinstance(g, Polygon) and g.area >= min_area:
        polys.append(g)
      elif isinstance(g, MultiPolygon):
        for p in g.geoms:
          if p.area >= min_area:
            polys.append(p)
  if not polys:
    return None
  if len(polys) == 1:
    return polys[0]
  return MultiPolygon(polys)


def round_coords(obj):
  if isinstance(obj, (list, tuple)):
    if obj and isinstance(obj[0], (int, float)):
      return [round(float(obj[0]), 2), round(float(obj[1]), 2)]
    return [round_coords(x) for x in obj]
  return obj


def geom_to_geojson(geom):
  d = mapping(geom)
  return {
      'type': d['type'],
      'coordinates': round_coords(d['coordinates']),
  }


def load_all_snapshots():
  """Load every snapshot in data/atlas so cross-snapshot references resolve cleanly."""
  snaps = {}
  paths = {}
  for p in glob.glob(os.path.join(ATLAS_DIR, '**', '*.geojson'), recursive=True):
    key = os.path.splitext(os.path.basename(p))[0]
    if key == 'neighbors':
      continue
    with open(p, encoding='utf-8') as f:
      snaps[key] = json.load(f)
    paths[key] = p
  return snaps, paths


def resolve_feature(snaps, snap_key, ref):
  if '/' in ref:
    src_key, fid = ref.split('/', 1)
  else:
    src_key, fid = snap_key, ref
  src = snaps.get(src_key)
  if not src:
    return None, fid
  for ft in src.get('features', []):
    if ft.get('id') == fid:
      return ft, fid
  return None, fid


def main():
  snaps, paths = load_all_snapshots()
  target_keys = sorted(
      k for k, p in paths.items()
      if os.path.basename(os.path.dirname(p)) in TARGET_GROUPS
  )
  print(f'Processing {len(target_keys)} snapshots across {TARGET_GROUPS}...')

  modified_keys = set()

  for skey in target_keys:
    doc = snaps[skey]
    raw_refs = list(doc['snapshot'].get('polities', []))
    drop_set = DROP_STUBS.get(skey, set())

    # Resolve all polities in this snapshot
    items = []
    seen_ids = set()
    for ref in raw_refs:
      ft, fid = resolve_feature(snaps, skey, ref)
      if not ft or fid in drop_set or fid in seen_ids:
        continue
      seen_ids.add(fid)
      g = extract_polygonal(set_precision(make_valid(shape(ft['geometry'])), 0.01), min_area=0.01)
      if g is None:
        continue
      items.append({
          'ref': ref,
          'fid': fid,
          'feat': ft,
          'geom': g,
          'orig_geom': g,
          'prio': priority_of(fid, ft.get('properties')),
          'changed': False,
      })

    # Sort by strict territorial priority
    order = sorted(range(len(items)), key=lambda i: items[i]['prio'])
    occupied = None
    kept_indices = set()

    for idx in order:
      it = items[idx]
      g = it['geom']
      if occupied is not None and g.intersects(occupied):
        inter = g.intersection(occupied)
        if inter.area > 0.002:
          g2 = extract_polygonal(set_precision(g.difference(occupied), 0.01), min_area=0.08)
          if g2 is None:
            # Completely subsumed by higher-priority regimes
            continue
          it['geom'] = g2
          it['changed'] = True
          g = g2
      kept_indices.add(idx)
      occupied = g if occupied is None else set_precision(unary_union([occupied, g]), 0.01)

    # Rebuild snapshot.polities and localize any trimmed polygons so we never break other snapshots
    local_by_id = {ft['id']: i for i, ft in enumerate(doc.get('features', []))}
    new_pols = []
    snap_dirty = False

    if len(kept_indices) != len(raw_refs) or drop_set:
      snap_dirty = True

    for idx, it in enumerate(items):
      if idx not in kept_indices:
        snap_dirty = True
        continue
      fid = it['fid']
      if it['changed']:
        snap_dirty = True
        g = it['geom']
        props = dict(it['feat'].get('properties') or {})
        # Ensure anchor lies strictly inside the trimmed polygon
        largest = max(g.geoms, key=lambda p: p.area) if isinstance(g, MultiPolygon) else g
        old_anc = props.get('anchor')
        need_new_anc = True
        if old_anc and len(old_anc) == 2:
          from shapely.geometry import Point
          if g.contains(Point(old_anc[0], old_anc[1])):
            need_new_anc = False
        if need_new_anc:
          rp = largest.representative_point()
          props['anchor'] = [round(rp.x, 2), round(rp.y, 2)]

        new_feat = {
            'type': 'Feature',
            'id': fid,
            'properties': props,
            'geometry': geom_to_geojson(g),
        }
        if fid in local_by_id:
          doc['features'][local_by_id[fid]] = new_feat
        else:
          local_by_id[fid] = len(doc['features'])
          doc['features'].append(new_feat)
        new_pols.append(fid)
      else:
        new_pols.append(it['ref'])

    if snap_dirty:
      doc['snapshot']['polities'] = new_pols
      modified_keys.add(skey)

  # Global orphan prune across modified files (never delete features still referenced by ANY snapshot)
  all_refs = set()
  for skey, doc in snaps.items():
    for list_key in ('polities', 'prefectures', 'regions'):
      for ref in doc['snapshot'].get(list_key, []):
        if '/' in ref:
          all_refs.add(ref)
        else:
          all_refs.add(f'{skey}/{ref}')

  for skey in modified_keys:
    doc = snaps[skey]
    doc['features'] = [
        ft for ft in doc.get('features', [])
        if f"{skey}/{ft['id']}" in all_refs
    ]
    with open(paths[skey], 'w', encoding='utf-8') as f:
      json.dump(doc, f, ensure_ascii=False, indent=2)
      f.write('\n')

  print(f'Saved {len(modified_keys)} jigsaw-cleaned snapshots.')

  # Audit maximum pairwise overlap across all 32 target snapshots
  worst_overlap = 0.0
  worst_pair = None
  for skey in target_keys:
    doc = snaps[skey]
    geoms = []
    for ref in doc['snapshot'].get('polities', []):
      ft, fid = resolve_feature(snaps, skey, ref)
      if not ft:
        continue
      g = extract_polygonal(make_valid(shape(ft['geometry'])), min_area=0.01)
      if g:
        geoms.append((fid, g))
    for i in range(len(geoms)):
      for j in range(i + 1, len(geoms)):
        if not geoms[i][1].intersects(geoms[j][1]):
          continue
        ov = geoms[i][1].intersection(geoms[j][1]).area
        if ov > worst_overlap:
          worst_overlap = ov
          worst_pair = (skey, geoms[i][0], geoms[j][0], round(ov, 5))

  print(f'AUDIT: max pairwise polity overlap across all {len(target_keys)} snapshots = {worst_overlap:.5f} deg^2 ({worst_pair})')


if __name__ == '__main__':
  main()
