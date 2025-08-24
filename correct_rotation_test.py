#!/usr/bin/env python3
"""
正しい回転処理のテスト
"""

from pathlib import Path
from plist_parser import PlistParser
from PIL import Image

def test_correct_rotation():
    """正しい回転処理をテスト"""
    
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    # 問題のスプライトをテスト
    problem_sprites = ["ava000_1_ar_right.png", "ava000_1_ar_right_hand.png"]
    
    for sprite_name in problem_sprites:
        if sprite_name not in plist_data.frames:
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        print(f"\n=== {sprite_name} ===")
        
        # Step 1: アトラスから切り出し
        frame_rect = (
            sprite_frame.frame_x,
            sprite_frame.frame_y,
            sprite_frame.frame_x + sprite_frame.frame_w,
            sprite_frame.frame_y + sprite_frame.frame_h
        )
        cropped = atlas_image.crop(frame_rect)
        print(f"Cropped from atlas: {cropped.size}")
        
        # Step 2: 回転テスト（リサイズなし）
        if sprite_frame.rotated:
            # 様々な回転を試す
            rotations = [
                ("original", cropped),
                ("rotate_90", cropped.transpose(Image.Transpose.ROTATE_90)),
                ("rotate_180", cropped.transpose(Image.Transpose.ROTATE_180)),  
                ("rotate_270", cropped.transpose(Image.Transpose.ROTATE_270)),
                ("flip_horizontal", cropped.transpose(Image.Transpose.FLIP_LEFT_RIGHT)),
                ("flip_vertical", cropped.transpose(Image.Transpose.FLIP_TOP_BOTTOM)),
            ]
            
            for rot_name, rot_img in rotations:
                filename = f"correct_{sprite_name.replace('.png', '')}_{rot_name}.png"
                rot_img.save(filename)
                print(f"  {rot_name}: {rot_img.size} -> {filename}")
            
            # Step 3: ソースキャンバスに配置（リサイズなしバージョン）
            source_w = sprite_frame.source_w
            source_h = sprite_frame.source_h
            paste_x = sprite_frame.source_rect_x
            paste_y = sprite_frame.source_rect_y
            
            print(f"Source canvas: {source_w} x {source_h}")
            print(f"Paste position: ({paste_x}, {paste_y})")
            
            # 各回転バージョンをキャンバスに配置してテスト
            for rot_name, rot_img in rotations[:4]:  # 最初の4つだけ
                if source_w > 0 and source_h > 0:
                    canvas = Image.new('RGBA', (source_w, source_h), (0, 0, 0, 0))
                    
                    # 配置可能かチェック
                    if (paste_x + rot_img.width <= source_w and 
                        paste_y + rot_img.height <= source_h and
                        paste_x >= 0 and paste_y >= 0):
                        canvas.paste(rot_img, (paste_x, paste_y))
                        canvas_filename = f"correct_{sprite_name.replace('.png', '')}_{rot_name}_canvas.png"
                        canvas.save(canvas_filename)
                        print(f"  Canvas {rot_name}: -> {canvas_filename}")
                    else:
                        print(f"  Canvas {rot_name}: 配置範囲外")
        
        print("-" * 40)

if __name__ == "__main__":
    test_correct_rotation()