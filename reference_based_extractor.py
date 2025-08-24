#!/usr/bin/env python3
"""
参考コードに基づいた正しい画像抽出実装
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import os
from pathlib import Path
from plist_parser import PlistParser


def extract_sprite_reference_style(atlas_image: Image.Image, sprite_frame) -> Image.Image:
    """
    参考コード（old_code/split_plist_to_images.py）に基づく正しい抽出処理
    """
    print(f"--- {sprite_frame.name} ---")
    print(f"rotated: {sprite_frame.rotated}")
    print(f"frame: ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w}x{sprite_frame.frame_h}")
    
    # Step 1: アトラスから切り出し
    x, y, w, h = sprite_frame.frame_x, sprite_frame.frame_y, sprite_frame.frame_w, sprite_frame.frame_h
    sprite = atlas_image.crop((x, y, x + w, y + h))
    print(f"  切り出し後: {sprite.size}")
    
    # Step 2: 回転処理（参考コードに基づく）
    if sprite_frame.rotated:
        # 参考コード: Image.ROTATE_90 を使用
        print(f"  回転処理: ROTATE_90")
        try:
            # 新しいPIL形式
            sprite = sprite.transpose(Image.Transpose.ROTATE_90)
        except AttributeError:
            # 古いPIL形式のフォールバック
            sprite = sprite.transpose(Image.ROTATE_90)
        print(f"  回転後: {sprite.size}")
    
    # Step 3: ソースサイズのキャンバスに配置
    if sprite_frame.source_w > 0 and sprite_frame.source_h > 0:
        final_w, final_h = sprite_frame.source_w, sprite_frame.source_h
        final_image = Image.new('RGBA', (final_w, final_h), (0, 0, 0, 0))
        
        # 参考コードと同じ方式で配置位置を決定
        if (sprite_frame.source_rect_x >= 0 and sprite_frame.source_rect_y >= 0):
            paste_x = sprite_frame.source_rect_x
            paste_y = sprite_frame.source_rect_y
            print(f"  配置位置: ({paste_x}, {paste_y})")
        else:
            # センタリング（参考コードのフォールバック）
            paste_x = (final_w - sprite.width) // 2
            paste_y = (final_h - sprite.height) // 2
            print(f"  センタリング位置: ({paste_x}, {paste_y})")
        
        final_image.paste(sprite, (paste_x, paste_y))
        print(f"  最終サイズ: {final_image.size}")
        return final_image
    else:
        print(f"  ソースサイズなし - 切り出し画像をそのまま返す")
        return sprite


def test_reference_extraction():
    """参考コード方式でのテスト"""
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    output_dir = Path("output/reference_extraction")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 問題のスプライトをテスト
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
        result_image = extract_sprite_reference_style(atlas_image, sprite_frame)
        
        if result_image:
            output_file = output_dir / f"{sprite_name.replace('.png', '')}_REF.png"
            result_image.save(str(output_file))
            print(f"  保存: {output_file}")
            success_count += 1
        else:
            print(f"  失敗: {sprite_name}")
        
        print()
    
    print(f"参考コード方式テスト結果: {success_count}/{len(test_sprites)} 成功")


def test_different_rotations():
    """異なる回転方向をテスト"""
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    atlas_image = Image.open(atlas_file)
    
    output_dir = Path("output/rotation_test")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 問題のスプライトで回転テスト
    problem_sprite = "ava000_1_ar_right.png"
    if problem_sprite in plist_data.frames:
        sprite_frame = plist_data.frames[problem_sprite]
        
        # アトラスから切り出し
        x, y, w, h = sprite_frame.frame_x, sprite_frame.frame_y, sprite_frame.frame_w, sprite_frame.frame_h
        sprite = atlas_image.crop((x, y, x + w, y + h))
        
        print(f"=== 回転方向テスト: {problem_sprite} ===")
        print(f"元サイズ: {sprite.size}")
        
        # 各種回転をテスト
        rotations = [
            ("original", sprite),
            ("transpose_90", sprite.transpose(Image.Transpose.ROTATE_90)),
            ("transpose_270", sprite.transpose(Image.Transpose.ROTATE_270)),
            ("transpose_180", sprite.transpose(Image.Transpose.ROTATE_180)),
        ]
        
        # PIL古形式も試す
        try:
            rotations.extend([
                ("old_rotate_90", sprite.transpose(Image.ROTATE_90)),
                ("old_rotate_270", sprite.transpose(Image.ROTATE_270)),
            ])
        except AttributeError:
            print("  古いPIL形式は利用不可")
        
        for rot_name, rot_img in rotations:
            output_file = output_dir / f"{problem_sprite.replace('.png', '')}_{rot_name}.png"
            rot_img.save(str(output_file))
            print(f"  {rot_name}: {rot_img.size} -> {output_file}")


if __name__ == "__main__":
    if PIL_AVAILABLE:
        print("=== 参考コード方式テスト ===")
        test_reference_extraction()
        print("\n=== 回転方向テスト ===")
        test_different_rotations()
    else:
        print("Pillow ライブラリが必要です")