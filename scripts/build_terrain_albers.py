#!/usr/bin/env python3
"""Build Albers Equal-Area Conic parchment hillshade relief and SVG-space quadtree tiles for Asia.

Mirrors AlbersProjector(1000, 700, {west: 25, east: 146, south: -10, north: 58}, {lon0: 85, lat1: 15, lat2: 45, lat0: 30})
in js/app.js and the #terrain-relief-img rect (-80, -40, 1160, 780) in index.html.

Elevation sources: AWS Terrain Tiles (Terrarium encoding, public domain SRTM / Copernicus GLO-90).
Only rendered hillshade imagery is written to assets/, never raw elevation grids.

Usage:
  uv run --with numpy --with pillow python scripts/build_terrain_albers.py --dem DIR --fetch --base --zooms 1,2
"""
import argparse
import concurrent.futures
import glob
import json
import math
import os
import shutil
import urllib.request

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'terrain')
BASE_PATH = os.path.join(ROOT, 'assets', 'terrain_relief.webp')
MOBILE_BASE_PATH = os.path.join(ROOT, 'assets', 'terrain_relief_mobile.webp')
DEM_TILE = 256
TILE_PX = 512

# Matches #ocean-bg (--water-fill: #d6e0de) and the parchment hillshade palette in css/style.css.
OCEAN_RGB = np.array([214, 224, 222], dtype=np.float32)
LIGHT = np.array([244, 236, 220], dtype=np.float32)
SHADOW = np.array([146, 124, 96], dtype=np.float32)

# Exact Albers Equal-Area Conic parameters shared with js/app.js
PROJ_W, PROJ_H = 1000.0, 700.0
WEST, EAST, SOUTH, NORTH = 25.0, 146.0, -10.0, 58.0
LON0, LAT1, LAT2, LAT0 = 85.0, 15.0, 45.0, 30.0
BASE_RECT = (-80.0, -40.0, 1160.0, 780.0)

DEG = math.pi / 180.0
RAD = 180.0 / math.pi
_N = 0.5 * (math.sin(LAT1 * DEG) + math.sin(LAT2 * DEG))
_C = math.cos(LAT1 * DEG) ** 2 + 2.0 * _N * math.sin(LAT1 * DEG)
_RHO0 = math.sqrt(_C - 2.0 * _N * math.sin(LAT0 * DEG)) / _N


def _raw_albers(lon_deg, lat_deg):
  theta = _N * (lon_deg - LON0) * DEG
  rho = math.sqrt(max(0.0, _C - 2.0 * _N * math.sin(lat_deg * DEG))) / _N
  return rho * math.sin(theta), _RHO0 - rho * math.cos(theta)


def _compute_fit():
  us, vs = [], []
  for i in range(41):
    t = i / 40.0
    for lon, lat in (
        (WEST + (EAST - WEST) * t, SOUTH),
        (WEST + (EAST - WEST) * t, NORTH),
        (WEST, SOUTH + (NORTH - SOUTH) * t),
        (EAST, SOUTH + (NORTH - SOUTH) * t),
    ):
      u, v = _raw_albers(lon, lat)
      us.append(u)
      vs.append(v)
  u_min, u_max = min(us), max(us)
  v_min, v_max = min(vs), max(vs)
  scale = min(PROJ_W / (u_max - u_min), PROJ_H / (v_max - v_min))
  pad_x = (PROJ_W - (u_max - u_min) * scale) * 0.5
  pad_y = (PROJ_H - (v_max - v_min) * scale) * 0.5
  return u_min, u_max, v_min, v_max, scale, pad_x, pad_y


U_MIN, U_MAX, V_MIN, V_MAX, SCALE, PAD_X, PAD_Y = _compute_fit()


def svg_to_geo_vec(sx, sy):
  """Vectorized inverse Albers: SVG (sx, sy) arrays -> (lon_deg, lat_deg) arrays."""
  u = (sx - PAD_X) / SCALE + U_MIN
  v = V_MAX - (sy - PAD_Y) / SCALE
  dy = _RHO0 - v
  rho = np.hypot(u, dy)
  theta = np.arctan2(u, dy)
  lon = LON0 + (theta / _N) * RAD
  sin_lat = np.clip((_C - (rho * _N) ** 2) / (2.0 * _N), -1.0, 1.0)
  lat = np.arcsin(sin_lat) * RAD
  return lon, lat


def _merc_y_norm(lat_deg):
  r = np.radians(np.clip(lat_deg, -85.0511, 85.0511))
  return (1.0 - np.log(np.tan(np.pi / 4.0 + r / 2.0)) / np.pi) * 0.5


def _needed_dem_tiles(zdem, rect=BASE_RECT):
  bx, by, bw, bh = rect
  xs = np.linspace(bx, bx + bw, 80)
  ys = np.linspace(by, by + bh, 60)
  gx, gy = np.meshgrid(xs, ys)
  lon, lat = svg_to_geo_vec(gx, gy)
  n = 2**zdem
  tx = np.clip(((lon + 180.0) / 360.0 * n).astype(int), 0, n - 1)
  ty = np.clip((_merc_y_norm(lat) * n).astype(int), 0, n - 1)
  tx0, tx1 = max(0, int(tx.min()) - 1), min(n - 1, int(tx.max()) + 1)
  ty0, ty1 = max(0, int(ty.min()) - 1), min(n - 1, int(ty.max()) + 1)
  return tx0, tx1, ty0, ty1


def fetch_dem_tiles(dem_dir, zdem):
  tx0, tx1, ty0, ty1 = _needed_dem_tiles(zdem)
  zdir = os.path.join(dem_dir, str(zdem))
  os.makedirs(zdir, exist_ok=True)
  missing = []
  for ty in range(ty0, ty1 + 1):
    for tx in range(tx0, tx1 + 1):
      p = os.path.join(zdir, f'{tx}_{ty}.png')
      if not os.path.exists(p):
        missing.append((tx, ty, p))
  if not missing:
    print(f'DEM z{zdem}: all {(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} tiles cached.')
    return

  print(f'DEM z{zdem}: fetching {len(missing)} AWS Terrarium tiles...')

  def _dl(item):
    tx, ty, path = item
    url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zdem}/{tx}/{ty}.png'
    req = urllib.request.Request(url, headers={'User-Agent': 'AsiaHistoryMap/1.0'})
    with urllib.request.urlopen(req, timeout=25) as resp:
      data = resp.read()
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
      f.write(data)
    os.replace(tmp, path)
    return True

  ok = 0
  with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
    for res in pool.map(_dl, missing):
      if res:
        ok += 1
  print(f'DEM z{zdem}: downloaded {ok}/{len(missing)} tiles.')


def decode_dem(path):
  a = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32)
  return a[..., 0] * 256.0 + a[..., 1] + a[..., 2] / 256.0 - 32768.0


def load_dem_mosaic(dem_dir, zdem):
  tx0, tx1, ty0, ty1 = _needed_dem_tiles(zdem)
  rows = (ty1 - ty0 + 1) * DEM_TILE
  cols = (tx1 - tx0 + 1) * DEM_TILE
  mosaic = np.full((rows, cols), -100.0, dtype=np.float32)
  for ty in range(ty0, ty1 + 1):
    for tx in range(tx0, tx1 + 1):
      p = os.path.join(dem_dir, str(zdem), f'{tx}_{ty}.png')
      if os.path.exists(p):
        r = (ty - ty0) * DEM_TILE
        c = (tx - tx0) * DEM_TILE
        mosaic[r:r + DEM_TILE, c:c + DEM_TILE] = decode_dem(p)
  return mosaic, tx0, ty0


def sample_dem_albers(mosaic, tx0, ty0, zdem, sx_grid, sy_grid):
  """Bilinearly sample DEM elevation (meters) at Albers SVG coordinates (sx_grid, sy_grid)."""
  lon, lat = svg_to_geo_vec(sx_grid, sy_grid)
  world = DEM_TILE * (2**zdem)
  gx = ((lon + 180.0) / 360.0) * world - tx0 * DEM_TILE
  gy = _merc_y_norm(lat) * world - ty0 * DEM_TILE

  h, w = mosaic.shape
  gx = np.clip(gx, 0.0, w - 1.001)
  gy = np.clip(gy, 0.0, h - 1.001)
  x0 = np.floor(gx).astype(np.int32)
  y0 = np.floor(gy).astype(np.int32)
  fx = gx - x0
  fy = gy - y0

  v00 = mosaic[y0, x0]
  v10 = mosaic[y0, x0 + 1]
  v01 = mosaic[y0 + 1, x0]
  v11 = mosaic[y0 + 1, x0 + 1]
  return (v00 * (1 - fx) * (1 - fy) +
          v10 * fx * (1 - fy) +
          v01 * (1 - fx) * fy +
          v11 * fx * fy)


def render_albers_hillshade(elev, svg_span_x, width_px, z_exag=4.2):
  """Compute parchment-toned hillshade directly in equal-area Albers SVG space."""
  meters_per_svg = 6371000.0 / SCALE
  px_m = (svg_span_x / float(width_px)) * meters_per_svg
  land_elev = np.maximum(elev, 0.0)
  dzdy, dzdx = np.gradient(land_elev * z_exag, px_m)
  slope = np.arctan(np.hypot(dzdx, dzdy))
  aspect = np.arctan2(-dzdx, dzdy)

  def shade(az_deg, alt_deg):
    az, alt = math.radians(az_deg), math.radians(alt_deg)
    return math.sin(alt) * np.cos(slope) + math.cos(alt) * np.sin(slope) * np.cos(az - aspect)

  hs = 0.6 * shade(315, 40) + 0.2 * shade(270, 40) + 0.2 * shade(0, 40)
  t = np.clip(hs / math.sin(math.radians(40)), 0.0, 1.0) ** 1.55
  mass = 1.0 - 0.30 * np.clip(slope / math.radians(38), 0.0, 1.0)
  hyp = 1.0 - 0.17 * np.clip((land_elev - 400.0) / 3200.0, 0.0, 1.0)
  land_rgb = (SHADOW + (LIGHT - SHADOW) * t[..., None]) * (mass * hyp)[..., None]

  is_land = elev > 0.5
  out = np.where(is_land[..., None], land_rgb, OCEAN_RGB)
  return np.clip(out, 0, 255).astype(np.uint8), is_land


def build_base(dem_dir, zdem=5):
  mosaic, tx0, ty0 = load_dem_mosaic(dem_dir, zdem)
  bx, by, bw, bh = BASE_RECT
  w_px, h_px = int(bw * 2), int(bh * 2)  # 2320 x 1560 (2 px per SVG unit)
  sx = np.linspace(bx + bw / (2 * w_px), bx + bw - bw / (2 * w_px), w_px, dtype=np.float32)
  sy = np.linspace(by + bh / (2 * h_px), by + bh - bh / (2 * h_px), h_px, dtype=np.float32)
  gx, gy = np.meshgrid(sx, sy)
  elev = sample_dem_albers(mosaic, tx0, ty0, zdem, gx, gy)
  rgb, _ = render_albers_hillshade(elev, bw, w_px, z_exag=4.6)

  img = Image.fromarray(rgb, 'RGB')
  img.save(BASE_PATH, 'WEBP', quality=82, method=6)
  img.resize((int(bw), int(bh)), Image.Resampling.LANCZOS).save(MOBILE_BASE_PATH, 'WEBP', quality=74, method=6)
  print(f'base: {w_px}x{h_px} from DEM z{zdem}, '
        f'{os.path.getsize(BASE_PATH) / 1048576:.2f} MB (mobile {os.path.getsize(MOBILE_BASE_PATH) / 1048576:.2f} MB)')


def build_svg_quadtree_level(dem_dir, z, zdem):
  """Slice BASE_RECT into (2^z x 2^z) axis-aligned SVG tiles rendered directly in Albers space."""
  mosaic, tx0, ty0 = load_dem_mosaic(dem_dir, zdem)
  bx, by, bw, bh = BASE_RECT
  grid = 2**z
  tile_w = bw / grid
  tile_h = bh / grid
  z_dir = os.path.join(OUT, str(z))
  shutil.rmtree(z_dir, ignore_errors=True)
  written = []
  pad = 2
  for ty in range(grid):
    for tx in range(grid):
      x0 = bx + tx * tile_w
      y0 = by + ty * tile_h
      dx = tile_w / TILE_PX
      dy = tile_h / TILE_PX
      sx = np.linspace(x0 - pad * dx + dx * 0.5, x0 + tile_w + pad * dx - dx * 0.5, TILE_PX + 2 * pad, dtype=np.float32)
      sy = np.linspace(y0 - pad * dy + dy * 0.5, y0 + tile_h + pad * dy - dy * 0.5, TILE_PX + 2 * pad, dtype=np.float32)
      gx, gy = np.meshgrid(sx, sy)
      elev = sample_dem_albers(mosaic, tx0, ty0, zdem, gx, gy)
      if elev[pad:-pad, pad:-pad].max() <= 0.5:
        continue
      rgb, _ = render_albers_hillshade(elev, tile_w + 2 * pad * dx, TILE_PX + 2 * pad, z_exag=max(2.6, 4.6 - 0.7 * z))
      core = rgb[pad:-pad, pad:-pad]
      tdir = os.path.join(z_dir, str(tx))
      os.makedirs(tdir, exist_ok=True)
      Image.fromarray(core, 'RGB').save(os.path.join(tdir, f'{ty}.webp'), 'WEBP', quality=76, method=6)
      written.append(f'{tx}_{ty}')
  return written


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument('--dem', required=True, help='Directory for cached Terrarium DEM tiles')
  ap.add_argument('--fetch', action='store_true', help='Download missing AWS Terrarium tiles')
  ap.add_argument('--base-zdem', type=int, default=5, help='DEM zoom level for base relief (default 5)')
  ap.add_argument('--base', action='store_true', help='Re-render assets/terrain_relief.webp')
  ap.add_argument('--zooms', default='', help='Comma-separated Albers SVG quadtree levels (e.g. 1,2)')
  args = ap.parse_args()

  if args.fetch:
    fetch_dem_tiles(args.dem, args.base_zdem)
    if args.zooms:
      for z in (int(v) for v in args.zooms.split(',') if v):
        fetch_dem_tiles(args.dem, min(7, args.base_zdem + max(0, z - 1)))

  if args.base:
    build_base(args.dem, args.base_zdem)

  for legacy in ('5', '6', '7'):
    lp = os.path.join(OUT, legacy)
    if os.path.isdir(lp):
      shutil.rmtree(lp)

  index_path = os.path.join(OUT, 'index.json')
  index = {
      'projection': 'albers-svg',
      'rect': list(BASE_RECT),
      'tileSize': TILE_PX,
      'levels': {},
  }
  if args.zooms:
    total = 0
    for z in (int(v) for v in args.zooms.split(',') if v):
      zdem = min(7, args.base_zdem + max(0, z - 1))
      tiles = build_svg_quadtree_level(args.dem, z, zdem)
      index['levels'][str(z)] = sorted(tiles)
      size = sum(os.path.getsize(p) for p in glob.glob(os.path.join(OUT, str(z), '*', '*.webp')))
      total += size
      print(f'albers z{z}: {len(tiles)} land tiles, {size / 1048576:.2f} MB')
    print(f'total tiles: {total / 1048576:.2f} MB')

  os.makedirs(OUT, exist_ok=True)
  with open(index_path, 'w', encoding='utf-8') as f:
    json.dump(index, f, separators=(',', ':'))


if __name__ == '__main__':
  main()
