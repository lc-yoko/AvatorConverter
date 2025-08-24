#!/usr/bin/env python3
"""
スプライトマッピングテスト
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from animation_player import AnimationRenderer

def test_sprite_mapping():
    """スプライトマッピングテスト"""
    renderer = AnimationRenderer()
    
    # アバターデータ読み込み
    avatar_dir = "data/avatar/ava000_1"
    if not renderer.load_sprite_data(avatar_dir):
        print("スプライトデータ読み込み失敗")
        return
    
    # モーションデータ読み込み
    mot_file = f"{avatar_dir}/idle_ava000_1.mot"
    if not renderer.load_motion_data(mot_file):
        print("モーションデータ読み込み失敗")
        return
    
    print("=== スプライトマッピングテスト ===")
    
    # 最初のフレームで使用されるスプライト名を確認
    if renderer.motion_data and len(renderer.motion_data.frames) > 0:
        frame_layers = renderer.motion_data.frames[0]
        
        print(f"フレーム0のレイヤー数: {len(frame_layers)}")
        print(f"読み込み済みスプライト数: {len(renderer.sprites)}")
        print(f"スプライト名リスト: {list(renderer.sprites.keys())}")
        print()
        
        for i, matrix in enumerate(frame_layers):
            motion_name = matrix.mc_name
            mapped_name = renderer._map_motion_name_to_sprite(motion_name)
            found = mapped_name in renderer.sprites
            
            print(f"Layer {i}: '{motion_name}' -> '{mapped_name}' (Found: {found})")
            
            if i >= 10:  # 最初の10レイヤーのみ表示
                break

if __name__ == "__main__":
    test_sprite_mapping()