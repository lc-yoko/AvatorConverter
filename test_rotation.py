#!/usr/bin/env python3
"""
回転修正のテスト
"""

from pathlib import Path
from plist_parser import PlistParser
from PIL import Image

def test_rotation_fix():
    """修正後の回転処理をテスト"""
    
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    # 問題のスプライトをテスト
    test_sprites = ["ava000_1_ar_right.png", "ava000_1_ar_right_hand.png"]
    
    for sprite_name in test_sprites:
        if sprite_name not in plist_data.frames:
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        print(f"\n=== {sprite_name} ===")
        print(f"rotated: {sprite_frame.rotated}")
        
        # 切り出し
        frame_rect = (
            sprite_frame.frame_x,
            sprite_frame.frame_y,
            sprite_frame.frame_x + sprite_frame.frame_w,
            sprite_frame.frame_y + sprite_frame.frame_h
        )
        cropped = atlas_image.crop(frame_rect)
        print(f"切り出し後: {cropped.size}")
        
        if sprite_frame.rotated:
            # 修正前: ROTATE_270
            old_rotated = cropped.transpose(Image.Transpose.ROTATE_270)
            old_rotated.save(f"test_{sprite_name.replace('.png', '')}_old.png")
            print(f"修正前(270度): {old_rotated.size}")
            
            # 修正後: ROTATE_90  
            new_rotated = cropped.transpose(Image.Transpose.ROTATE_90)
            new_rotated.save(f"test_{sprite_name.replace('.png', '')}_new.png")
            print(f"修正後(90度): {new_rotated.size}")
            
            # 確認用：無回転も保存
            cropped.save(f"test_{sprite_name.replace('.png', '')}_original.png")
            print(f"元画像: {cropped.size}")

if __name__ == "__main__":
    test_rotation_fix()