#!/usr/bin/env python3
"""
回転スプライトの位置ずれ問題を詳しく調査
"""

from pathlib import Path
from plist_parser import PlistParser
from PIL import Image, ImageDraw

def debug_rotation_position():
    """回転スプライトの位置問題を詳しく調査"""
    
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    print(f"アトラス画像サイズ: {atlas_image.size}")
    
    # 問題のスプライトを詳しく調査
    problem_sprites = ["ava000_1_ar_right.png", "ava000_1_ar_right_hand.png"]
    
    # 比較用の正常なスプライトも追加
    normal_sprites = ["ava000_1_ar_left.png", "ava000_1_ar_left_hand.png"]
    
    all_sprites = problem_sprites + normal_sprites
    
    # アトラス画像に矩形を描画してデバッグ
    debug_atlas = atlas_image.copy()
    draw = ImageDraw.Draw(debug_atlas)
    
    colors = ['red', 'blue', 'green', 'orange']
    
    for i, sprite_name in enumerate(all_sprites):
        if sprite_name not in plist_data.frames:
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        color = colors[i % len(colors)]
        
        print(f"\n=== {sprite_name} ===")
        print(f"frame: ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w}x{sprite_frame.frame_h}")
        print(f"rotated: {sprite_frame.rotated}")
        print(f"offset: ({sprite_frame.offset_x}, {sprite_frame.offset_y})")
        print(f"sourceSize: {sprite_frame.source_w}x{sprite_frame.source_h}")
        print(f"sourceColorRect: ({sprite_frame.source_rect_x}, {sprite_frame.source_rect_y}) {sprite_frame.source_rect_w}x{sprite_frame.source_rect_h}")
        
        # アトラス上の位置に矩形描画
        frame_rect = (
            sprite_frame.frame_x,
            sprite_frame.frame_y,
            sprite_frame.frame_x + sprite_frame.frame_w,
            sprite_frame.frame_y + sprite_frame.frame_h
        )
        
        draw.rectangle(frame_rect, outline=color, width=2)
        draw.text((sprite_frame.frame_x, sprite_frame.frame_y - 15), 
                 sprite_name.replace('ava000_1_', '').replace('.png', ''), 
                 fill=color)
        
        print(f"アトラス矩形: {frame_rect}")
        
        # 実際の切り出し処理をテスト
        try:
            cropped = atlas_image.crop(frame_rect)
            print(f"切り出し後サイズ: {cropped.size}")
            
            if sprite_frame.rotated:
                # 現在の処理（修正後）
                rotated_current = cropped.transpose(Image.Transpose.ROTATE_90)
                print(f"ROTATE_90後: {rotated_current.size}")
                
                # 他の回転も試す
                rotated_270 = cropped.transpose(Image.Transpose.ROTATE_270)
                print(f"ROTATE_270後: {rotated_270.size}")
                
                rotated_180 = cropped.transpose(Image.Transpose.ROTATE_180)
                print(f"ROTATE_180後: {rotated_180.size}")
                
                # すべて保存
                cropped.save(f"pos_debug_{sprite_name.replace('.png', '')}_original.png")
                rotated_current.save(f"pos_debug_{sprite_name.replace('.png', '')}_rot90.png")
                rotated_270.save(f"pos_debug_{sprite_name.replace('.png', '')}_rot270.png")
                rotated_180.save(f"pos_debug_{sprite_name.replace('.png', '')}_rot180.png")
                
                print(f"保存完了: pos_debug_{sprite_name.replace('.png', '')}_*.png")
                
                # Cocos2D-X的な回転処理も試す
                # 回転後のサイズが期待するサイズと合っているかチェック
                expected_w = sprite_frame.source_rect_w
                expected_h = sprite_frame.source_rect_h
                print(f"期待するサイズ: {expected_w}x{expected_h}")
                print(f"ROTATE_90結果: {rotated_current.size} - 一致: {rotated_current.size == (expected_w, expected_h)}")
                print(f"ROTATE_270結果: {rotated_270.size} - 一致: {rotated_270.size == (expected_w, expected_h)}")
                
            else:
                # 回転なしの場合
                cropped.save(f"pos_debug_{sprite_name.replace('.png', '')}_normal.png")
                print(f"保存完了: pos_debug_{sprite_name.replace('.png', '')}_normal.png")
        
        except Exception as e:
            print(f"処理エラー: {e}")
    
    # デバッグ用アトラス保存
    debug_atlas.save("debug_atlas_with_rectangles.png")
    print(f"\nデバッグ用アトラス保存: debug_atlas_with_rectangles.png")

if __name__ == "__main__":
    debug_rotation_position()