#!/usr/bin/env python3
"""
座標計算デバッグ
"""

from animation_player import AnimationRenderer

def debug_coordinates():
    """座標計算のデバッグ"""
    renderer = AnimationRenderer()
    
    # データ読み込み
    avatar_dir = "data/avatar/ava000_1"
    if not renderer.load_sprite_data(avatar_dir):
        print("スプライトデータ読み込み失敗")
        return
    
    if not renderer.load_motion_data(f"{avatar_dir}/idle_ava000_1.mot"):
        print("モーションデータ読み込み失敗")
        return
    
    print("=== 座標計算デバッグ ===")
    print(f"ステージサイズ: {renderer.motion_data.stage_width}x{renderer.motion_data.stage_height}")
    print(f"キャンバスサイズ: {renderer.canvas_width}x{renderer.canvas_height}")
    print()
    
    # 最初のフレームの最初の3レイヤーの座標を確認
    frame_layers = renderer.motion_data.frames[0]
    
    for i, matrix in enumerate(frame_layers[:3]):
        print(f"Layer {i}: {matrix.mc_name}")
        print(f"  Matrix tx={matrix.tx}, ty={matrix.ty}")
        print(f"  Matrix a={matrix.a}, b={matrix.b}, c={matrix.c}, d={matrix.d}")
        
        # 新しい計算方式（元実装準拠）
        canvas_center_x = renderer.canvas_width // 2
        canvas_center_y = renderer.canvas_height // 2
        cocos_x = matrix.tx
        cocos_y = -matrix.ty + renderer.motion_data.stage_height
        pos_x = canvas_center_x + (cocos_x - renderer.motion_data.stage_width // 2)
        pos_y = canvas_center_y - (cocos_y - renderer.motion_data.stage_height // 2)
        print(f"  現在の計算: ({pos_x}, {pos_y})")
        
        # シンプルな方式
        simple_x = canvas_center_x + matrix.tx
        simple_y = canvas_center_y + matrix.ty
        print(f"  シンプル: ({simple_x}, {simple_y})")
        
        # 元実装風
        old_cocos_x = canvas_center_x + matrix.tx
        old_cocos_y = canvas_center_y + (-matrix.ty + renderer.motion_data.stage_height)
        print(f"  Cocos風: ({old_cocos_x}, {old_cocos_y})")
        print()

if __name__ == "__main__":
    debug_coordinates()