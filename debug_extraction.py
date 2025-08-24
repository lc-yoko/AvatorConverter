#!/usr/bin/env python3
"""
画像切り出しのデバッグツール
"""

from pathlib import Path
from plist_parser import PlistParser
from PIL import Image

def debug_specific_sprites():
    """問題のあるスプライトを詳しく調べる"""
    
    # plistデータ読み込み
    plist_file = "data/avatar/ava000_1/img/ava000_1.plist"
    atlas_file = "data/avatar/ava000_1/img/ava000_1.png"
    
    plist_data = PlistParser.parse_plist_file(plist_file)
    if not plist_data:
        print("plist読み込み失敗")
        return
    
    atlas_image = Image.open(atlas_file)
    print(f"アトラス画像サイズ: {atlas_image.size}")
    
    # 問題のスプライトを調査
    problem_sprites = ["ava000_1_ar_right.png", "ava000_1_ar_right_hand.png"]
    
    for sprite_name in problem_sprites:
        if sprite_name not in plist_data.frames:
            print(f"スプライト未発見: {sprite_name}")
            continue
            
        sprite_frame = plist_data.frames[sprite_name]
        print(f"\n=== {sprite_name} ===")
        print(f"frame位置: ({sprite_frame.frame_x}, {sprite_frame.frame_y})")
        print(f"frameサイズ: {sprite_frame.frame_w} x {sprite_frame.frame_h}")
        print(f"rotated: {sprite_frame.rotated}")
        print(f"offset: ({sprite_frame.offset_x}, {sprite_frame.offset_y})")
        print(f"sourceSize: {sprite_frame.source_w} x {sprite_frame.source_h}")
        print(f"sourceColorRect: ({sprite_frame.source_rect_x}, {sprite_frame.source_rect_y}) {sprite_frame.source_rect_w} x {sprite_frame.source_rect_h}")
        
        # 切り出し処理をトレース
        frame_rect = (
            sprite_frame.frame_x,
            sprite_frame.frame_y,
            sprite_frame.frame_x + sprite_frame.frame_w,
            sprite_frame.frame_y + sprite_frame.frame_h
        )
        print(f"切り出し矩形: {frame_rect}")
        
        # 実際に切り出してみる
        try:
            # アトラスから切り出し
            cropped = atlas_image.crop(frame_rect)
            print(f"切り出し後サイズ: {cropped.size}")
            
            # 回転処理
            if sprite_frame.rotated:
                print("90度回転を適用")
                # 現在の回転処理
                rotated = cropped.transpose(Image.Transpose.ROTATE_270)
                print(f"回転後サイズ: {rotated.size}")
                
                # テスト保存
                debug_file = f"debug_{sprite_name.replace('.png', '')}_current.png"
                rotated.save(debug_file)
                print(f"デバッグ保存: {debug_file}")
                
                # 別の回転方向もテスト
                rotated_90 = cropped.transpose(Image.Transpose.ROTATE_90)
                debug_file_90 = f"debug_{sprite_name.replace('.png', '')}_rotate90.png"
                rotated_90.save(debug_file_90)
                print(f"90度回転テスト: {debug_file_90}")
                
            else:
                cropped.save(f"debug_{sprite_name.replace('.png', '')}_no_rotate.png")
                print(f"回転なし保存: debug_{sprite_name.replace('.png', '')}_no_rotate.png")
                
        except Exception as e:
            print(f"切り出しエラー: {e}")
    
    # 比較用に正常なスプライトも確認
    print(f"\n=== 正常なスプライト（比較用） ===")
    normal_sprite = "ava000_1_ar_left.png"
    if normal_sprite in plist_data.frames:
        sprite_frame = plist_data.frames[normal_sprite]
        print(f"{normal_sprite}:")
        print(f"  rotated: {sprite_frame.rotated}")
        print(f"  frame: ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w}x{sprite_frame.frame_h}")

if __name__ == "__main__":
    debug_specific_sprites()