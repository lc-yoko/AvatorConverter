#!/usr/bin/env python3
"""
Cocos2D-X rotated sprite の正確な仕様を調査
"""

from pathlib import Path
from plist_parser import PlistParser
from PIL import Image

def investigate_rotation_spec():
    """回転スプライトの正確な仕様を調査"""
    
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    print(f"=== Cocos2D-X Rotated Sprite Investigation ===")
    print(f"Atlas size: {atlas_image.size}")
    
    # 回転ありと回転なしのスプライトを比較
    test_cases = [
        {"name": "ava000_1_ar_left.png", "rotated": False},      # 正常
        {"name": "ava000_1_ar_right.png", "rotated": True},     # 問題
        {"name": "ava000_1_ar_left_hand.png", "rotated": False}, # 正常
        {"name": "ava000_1_ar_right_hand.png", "rotated": True}, # 問題
    ]
    
    for case in test_cases:
        sprite_name = case["name"]
        if sprite_name not in plist_data.frames:
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        print(f"\n--- {sprite_name} ---")
        print(f"Expected rotated: {case['rotated']}")
        print(f"Actual rotated: {sprite_frame.rotated}")
        print(f"Frame (atlas): ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w} x {sprite_frame.frame_h}")
        print(f"SourceSize: {sprite_frame.source_w} x {sprite_frame.source_h}")
        print(f"SourceColorRect: ({sprite_frame.source_rect_x}, {sprite_frame.source_rect_y}) {sprite_frame.source_rect_w} x {sprite_frame.source_rect_h}")
        print(f"Offset: ({sprite_frame.offset_x}, {sprite_frame.offset_y})")
        
        # アトラスから切り出し
        frame_rect = (
            sprite_frame.frame_x,
            sprite_frame.frame_y,
            sprite_frame.frame_x + sprite_frame.frame_w,
            sprite_frame.frame_y + sprite_frame.frame_h
        )
        cropped = atlas_image.crop(frame_rect)
        print(f"Cropped size: {cropped.size}")
        
        # 無加工で保存
        cropped.save(f"investigate_{sprite_name.replace('.png', '')}_raw.png")
        
        if sprite_frame.rotated:
            print(f"\n** Rotation Analysis for {sprite_name} **")
            
            # sourceColorRect のサイズと比較
            expected_final_w = sprite_frame.source_rect_w
            expected_final_h = sprite_frame.source_rect_h
            print(f"Expected final size: {expected_final_w} x {expected_final_h}")
            
            # 重要な仮説：
            # - frame は回転後のサイズ（アトラス上での実際のサイズ）
            # - sourceColorRect は回転前のサイズ（期待される最終サイズ）
            
            # 仮説1: frame size と sourceColorRect size の関係
            frame_w, frame_h = sprite_frame.frame_w, sprite_frame.frame_h
            source_rect_w, source_rect_h = sprite_frame.source_rect_w, sprite_frame.source_rect_h
            
            print(f"Frame W x H: {frame_w} x {frame_h}")
            print(f"SourceRect W x H: {source_rect_w} x {source_rect_h}")
            
            # 仮説：rotated=true の場合、frameのサイズは90度回転済み
            # つまり frame_w = source_rect_h, frame_h = source_rect_w であるべき
            if frame_w == source_rect_h and frame_h == source_rect_w:
                print("✓ 仮説確認: frame size = rotated(sourceRect size)")
                print("  → アトラス上で時計回りに90度回転済み")
                print("  → 復元には反時計回りに90度回転が必要")
                rotation_needed = "ROTATE_90 (counter-clockwise)"
            else:
                print("✗ 仮説不一致: サイズ関係が異なる")
                rotation_needed = "Unknown"
            
            print(f"Required rotation: {rotation_needed}")
            
            # 各回転パターンをテスト
            rotations = [
                ("No rotation", cropped),
                ("ROTATE_90", cropped.transpose(Image.Transpose.ROTATE_90)),
                ("ROTATE_180", cropped.transpose(Image.Transpose.ROTATE_180)),
                ("ROTATE_270", cropped.transpose(Image.Transpose.ROTATE_270)),
            ]
            
            for rot_name, rot_img in rotations:
                print(f"  {rot_name}: {rot_img.size}")
                rot_img.save(f"investigate_{sprite_name.replace('.png', '')}_{rot_name.replace(' ', '_').lower()}.png")
                
                # サイズがsourceColorRectと一致するかチェック
                matches_expected = rot_img.size == (expected_final_w, expected_final_h)
                print(f"    Matches expected: {matches_expected}")
        
        print("-" * 50)

if __name__ == "__main__":
    investigate_rotation_spec()