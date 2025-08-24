#!/usr/bin/env python3
"""
参考コードに基づいた正しい画像抽出（簡略版）
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import os
from pathlib import Path
from plist_parser import PlistParser

def extract_sprites_simple(atlas_image_path: str, plist_path: str, output_dir: str):
    """参考コードの方式でスプライト抽出"""
    
    # plistデータ解析
    plist_data = PlistParser.parse_plist_file(plist_path)
    if not plist_data:
        print(f"plist解析失敗: {plist_path}")
        return
    
    # アトラス画像読み込み
    atlas_image = Image.open(atlas_image_path)
    
    # 出力ディレクトリ作成
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"スプライト抽出開始: {len(plist_data.frames)} 個")
    
    success_count = 0
    for sprite_name, sprite_frame in plist_data.frames.items():
        # アトラスから切り出し（参考コードと同じ）
        x, y, w, h = sprite_frame.frame_x, sprite_frame.frame_y, sprite_frame.frame_w, sprite_frame.frame_h
        cropped = atlas_image.crop((x, y, x + w, y + h))
        
        print(f"--- {sprite_name} ---")
        print(f"  rotated: {sprite_frame.rotated}")
        print(f"  frame: ({x}, {y}) {w}x{h}")
        print(f"  切り出し後: {cropped.size}")
        
        # 回転処理（参考コードと同じ: rotated=true の場合、時計回りROTATE_270）
        if sprite_frame.rotated:
            print("  回転処理: ROTATE_270 (時計回り90°)")
            try:
                # 新しいPIL形式
                cropped = cropped.transpose(Image.Transpose.ROTATE_270)
            except AttributeError:
                # 古いPIL形式
                cropped = cropped.transpose(Image.ROTATE_270)
            print(f"  回転後: {cropped.size}")
        
        # ファイル名から.pngを除去して再追加
        output_name = sprite_name if sprite_name.lower().endswith('.png') else f"{sprite_name}.png"
        output_file = output_path / output_name
        
        # 保存（参考コードと同じ: そのまま保存）
        cropped.save(str(output_file))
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
    output_dir = "output/fixed_extraction"
    
    if Path(atlas_file).exists() and Path(plist_file).exists():
        extract_sprites_simple(atlas_file, plist_file, output_dir)
    else:
        print(f"ファイルが見つかりません:")
        print(f"  atlas: {atlas_file}")
        print(f"  plist: {plist_file}")

if __name__ == "__main__":
    main()