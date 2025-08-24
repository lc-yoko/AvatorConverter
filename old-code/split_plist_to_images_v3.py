# -*- coding: utf-8 -*-
"""
plist + spritesheet -> per-part PNG exporter (with rule file)
- TexturePacker/cocos2d 形式を想定
- --rules で YAML の回転ルールを読み込めます
- そのほか v2 と同じ: --atlas-rotation/--force-ccw/--force-cw も使用可
"""
import argparse, os, re, sys, plistlib, fnmatch
from PIL import Image

try:
    import yaml  # PyYAML
    HAVE_YAML = True
except Exception:
    HAVE_YAML = False

def parse_size(s):
    if isinstance(s, dict):
        return int(s.get('w') or s.get('width') or 0), int(s.get('h') or s.get('height') or 0)
    m = re.search(r'\{?\s*(\d+)\s*,\s*(\d+)\s*\}?', str(s))
    return (int(m.group(1)), int(m.group(2))) if m else (0,0)

def parse_rect(s):
    if isinstance(s, dict):
        x = int(s.get('x') or 0); y = int(s.get('y') or 0)
        w = int(s.get('w') or s.get('width') or 0)
        h = int(s.get('h') or s.get('height') or 0)
        return (x,y,w,h)
    m = re.search(r'\{\s*\{?\s*(\d+)\s*,\s*(\d+)\s*\}?\s*,\s*\{?\s*(\d+)\s*,\s*(\d+)\s*\}?\s*\}', str(s))
    return tuple(map(int, m.groups())) if m else (0,0,0,0)

def to_bool(v):
    if isinstance(v, bool): return v
    if v is None: return False
    s = str(v).strip().lower()
    return s in ('1','true','yes','y')

def ensure_dir(p): os.makedirs(p, exist_ok=True)

def pick_frame_dict(f):
    rect = f.get('frame') or f.get('textureRect') or f.get('TextureRect')
    rotated = f.get('rotated')
    if rotated is None:
        rotated = f.get('textureRotated') or f.get('TextureRotated') or False
    return rect, rotated

def load_rules(path_or_none):
    rules = {
        "atlas_rotation": "cw",   # 既定：TPはほぼCW
        "force_ccw": [],          # グロブ/ワイルドカードの配列（例: "*_ar_right*")
        "force_cw":  [],
        "exact": {}               # 完全一致の辞書 { "name.png": "ccw" }
    }
    # デフォルト検索: カレントに split_rules.yml があれば読む
    if path_or_none is None and os.path.exists("split_rules.yml"):
        path_or_none = "split_rules.yml"
    if path_or_none is None:
        return rules, None
    if not HAVE_YAML:
        print("[WARN] PyYAMLが無いため --rules は無視されます（pip install pyyaml）")
        return rules, None
    with open(path_or_none, "r", encoding="utf-8") as fp:
        user = yaml.safe_load(fp) or {}
    for k in ("atlas_rotation","force_ccw","force_cw","exact"):
        if k in user:
            rules[k] = user[k]
    return rules, path_or_none

def decide_unrotate(name, is_rot, default_unrotate, cli_force_ccw, cli_force_cw, rules):
    # 1) CLIが最優先（その場での強制）
    if name in cli_force_ccw: return Image.ROTATE_90
    if name in cli_force_cw:  return Image.ROTATE_270
    # 2) exact
    ex = rules.get("exact") or {}
    v = ex.get(name) or ex.get(name + ("" if name.lower().endswith(".png") else ".png"))
    if v == "ccw": return Image.ROTATE_90
    if v == "cw":  return Image.ROTATE_270
    # 3) pattern
    for pat in rules.get("force_ccw") or []:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(name + ".png", pat):
            return Image.ROTATE_90
    for pat in rules.get("force_cw") or []:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(name + ".png", pat):
            return Image.ROTATE_270
    # 4) デフォルト
    return default_unrotate if is_rot else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plist', required=True)
    ap.add_argument('--png', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--atlas-rotation', dest='atlas_rotation', choices=['cw','ccw'], default=None,
                    help='ルール未指定時の既定。TP想定ならcw。')
    ap.add_argument('--force-ccw', nargs='*', default=[], help='この名前は必ずCCWで戻す（CLI最優先）')
    ap.add_argument('--force-cw',  nargs='*', default=[], help='この名前は必ずCWで戻す（CLI最優先）')
    ap.add_argument('--rules', default=None, help='YAMLルールファイル（無指定なら split_rules.yml を探す）')
    args = ap.parse_args()

    # ルール読み込み
    rules, rules_path = load_rules(args.rules)
    if args.atlas_rotation:
        rules["atlas_rotation"] = args.atlas_rotation
    if rules_path:
        print(f"[INFO] ルール: {os.path.abspath(rules_path)}  atlas_rotation={rules['atlas_rotation']}")

    default_unrotate = Image.ROTATE_90 if rules["atlas_rotation"] == 'cw' else Image.ROTATE_270

    with open(args.plist, 'rb') as fp:
        data = plistlib.load(fp)

    frames = data.get('frames') or data
    if not isinstance(frames, dict):
        print('[ERR] plist frames が見つかりません'); sys.exit(1)

    sheet = Image.open(args.png).convert('RGBA')
    ensure_dir(args.out)

    exported, rotated_fix, missed = 0, [], []
    for raw_name, f in frames.items():
        name = str(raw_name)
        rect, rotated = pick_frame_dict(f)
        if not rect:
            missed.append(name); continue

        x, y, w, h = parse_rect(rect)
        is_rot = to_bool(rotated)
        crop_w, crop_h = (h, w) if is_rot else (w, h)
        region = sheet.crop((x, y, x + crop_w, y + crop_h))

        unrotate = decide_unrotate(
            name, is_rot, default_unrotate,
            set(args.force_ccw), set(args.force_cw), rules
        )
        if unrotate is not None:
            region = region.transpose(unrotate)
            if is_rot: rotated_fix.append(name)

        out_name = name if name.lower().endswith('.png') else f'{name}.png'
        out_path = os.path.join(args.out, out_name)
        region.save(out_path)
        exported += 1

    print(f'OK: 出力 {exported} 枚 → {args.out}')
    if rotated_fix:
        print('[INFO] 回転補正:', ', '.join(rotated_fix))
    if missed:
        print('[WARN] rect取得不可でスキップ:', ', '.join(missed))

if __name__ == '__main__':
    main()
