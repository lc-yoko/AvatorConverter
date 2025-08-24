#!/usr/bin/env python3
"""
最終的に正しい画像抽出処理
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import os
from pathlib import Path
from plist_parser import PlistParser, PlistData, SpriteFrame


def extract_sprite_correctly(atlas_image: Image.Image, sprite_frame: SpriteFrame) -> Image.Image:
    """
    正しいスプライト抽出処理
    
    結論：Cocos2D-X の rotated: true は回転不要
    - rotated: true でもアトラスから切り出したものをそのまま使用
    - サイズ変更も不要
    - ソースキャンバスへの配置は sourceColorRect の位置を使用
    """
    
    print(f"--- {sprite_frame.name} ---")
    print(f"rotated: {sprite_frame.rotated}")
    print(f"frame: ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w}x{sprite_frame.frame_h}")
    print(f"sourceSize: {sprite_frame.source_w}x{sprite_frame.source_h}")  
    print(f"sourceColorRect: ({sprite_frame.source_rect_x}, {sprite_frame.source_rect_y}) {sprite_frame.source_rect_w}x{sprite_frame.source_rect_h}")
    
    # Step 1: アトラスから切り出し
    frame_rect = (
        sprite_frame.frame_x,
        sprite_frame.frame_y,
        sprite_frame.frame_x + sprite_frame.frame_w,
        sprite_frame.frame_y + sprite_frame.frame_h
    )
    
    if (frame_rect[0] < 0 or frame_rect[1] < 0 or 
        frame_rect[2] > atlas_image.width or frame_rect[3] > atlas_image.height):
        print(f"  エラー: フレーム範囲外: {frame_rect}")
        return None
    
    cropped_image = atlas_image.crop(frame_rect)
    print(f"  切り出し後: {cropped_image.size}")
    
    # Step 2: 回転処理を行わない！
    # rotated: true でも、実際には回転させずにそのまま使用する
    # これがCocos2D-Xの正しい挙動
    
    # Step 3: ソースキャンバスに配置
    if sprite_frame.source_w > 0 and sprite_frame.source_h > 0:
        # 透明キャンバス作成
        final_image = Image.new('RGBA', (sprite_frame.source_w, sprite_frame.source_h), (0, 0, 0, 0))
        
        # sourceColorRect の位置に配置
        paste_x = sprite_frame.source_rect_x
        paste_y = sprite_frame.source_rect_y
        
        print(f"  キャンバス: {sprite_frame.source_w}x{sprite_frame.source_h}")
        print(f"  配置位置: ({paste_x}, {paste_y})")
        
        # 配置可能性チェック
        if (paste_x + cropped_image.width <= sprite_frame.source_w and 
            paste_y + cropped_image.height <= sprite_frame.source_h and
            paste_x >= 0 and paste_y >= 0):
            final_image.paste(cropped_image, (paste_x, paste_y))
            print(f"  OK 正常配置")
            return final_image
        else:
            print(f"  警告: 配置範囲外 - 切り出し画像をそのまま返す")
            return cropped_image
    else:
        print(f"  ソースサイズ情報なし - 切り出し画像をそのまま返す")
        return cropped_image


def test_final_extraction():
    """最終抽出テスト"""
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    output_dir = Path("output/final_correct")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 問題のスプライト + 正常なスプライト（比較用）
    test_sprites = [
        "ava000_1_ar_left.png",      # 正常（rotated=false）
        "ava000_1_ar_right.png",     # 問題（rotated=true）
        "ava000_1_ar_left_hand.png", # 正常（rotated=false）
        "ava000_1_ar_right_hand.png" # 問題（rotated=true）
    ]
    
    success_count = 0
    for sprite_name in test_sprites:
        if sprite_name not in plist_data.frames:
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        result_image = extract_sprite_correctly(atlas_image, sprite_frame)
        
        if result_image:
            output_file = output_dir / f"{sprite_name.replace('.png', '')}_FINAL.png"
            result_image.save(str(output_file))
            print(f"  保存: {output_file}")
            success_count += 1
        else:
            print(f"  失敗: {sprite_name}")
        
        print()
    
    print(f"最終テスト結果: {success_count}/{len(test_sprites)} 成功")


if __name__ == "__main__":
    if PIL_AVAILABLE:
        test_final_extraction()
    else:
        print("Pillow ライブラリが必要です")