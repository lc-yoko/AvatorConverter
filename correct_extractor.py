#!/usr/bin/env python3
"""
v3参考コードに基づいた正しい画像抽出実装
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import os
from pathlib import Path
from plist_parser import PlistParser

def extract_sprites_correct(atlas_image_path: str, plist_path: str, output_dir: str):
    """v3参考コードの正しい方式でスプライト抽出"""
    
    # plistデータ解析
    plist_data = PlistParser.parse_plist_file(plist_path)
    if not plist_data:
        print(f"plist解析失敗: {plist_path}")
        return
    
    # アトラス画像読み込み
    atlas_image = Image.open(atlas_image_path).convert('RGBA')
    
    # 出力ディレクトリ作成
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"スプライト抽出開始: {len(plist_data.frames)} 個")
    
    # v3参考コード方式: デフォルトは ROTATE_90 (cw=clockwise の場合)
    default_unrotate = Image.ROTATE_90  # v3コードの107行目に相当
    
    success_count = 0
    for sprite_name, sprite_frame in plist_data.frames.items():
        print(f"--- {sprite_name} ---")
        
        # フレーム情報取得
        x, y, w, h = sprite_frame.frame_x, sprite_frame.frame_y, sprite_frame.frame_w, sprite_frame.frame_h
        is_rot = sprite_frame.rotated
        
        print(f"  rotated: {is_rot}")
        print(f"  frame: ({x}, {y}) {w}x{h}")
        
        # v3参考コード方式: rotated=true の場合、切り出しサイズを入れ替え (128行目)
        crop_w, crop_h = (h, w) if is_rot else (w, h)
        print(f"  切り出しサイズ: {crop_w}x{crop_h}")
        
        # アトラスから切り出し (129行目)
        region = atlas_image.crop((x, y, x + crop_w, y + crop_h))
        print(f"  切り出し後: {region.size}")
        
        # v3参考コード方式: 回転処理 (135-136行目)
        if is_rot:
            print("  回転処理: ROTATE_90 (v3方式)")
            region = region.transpose(default_unrotate)
            print(f"  回転後: {region.size}")
        
        # ファイル名処理 (139行目)
        output_name = sprite_name if sprite_name.lower().endswith('.png') else f"{sprite_name}.png"
        output_file = output_path / output_name
        
        # 保存 (141行目)
        region.save(str(output_file))
        print(f"  保存: {output_file}")
        success_count += 1
        print()
    
    print(f"抽出完了: {success_count}/{len(plist_data.frames)} 個")

def main():
    """テスト実行"""
    if not PIL_AVAILABLE:
        print("Pillow ライブラリが必要です")
        return
    
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    output_dir = "output/correct_extraction"
    
    if Path(atlas_file).exists() and Path(plist_file).exists():
        extract_sprites_correct(atlas_file, plist_file, output_dir)
    else:
        print(f"ファイルが見つかりません:")
        print(f"  atlas: {atlas_file}")
        print(f"  plist: {plist_file}")

if __name__ == "__main__":
    main()