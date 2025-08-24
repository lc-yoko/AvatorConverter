#!/usr/bin/env python3
"""
ava001_1データでの詳細テスト
"""

from animation_player import AnimationRenderer

def test_ava001_1():
    """ava001_1の座標詳細テスト"""
    renderer = AnimationRenderer()
    
    # ava001_1データ読み込み
    avatar_dir = "extracted_sprites/ava001_1"
    renderer.load_sprite_data(avatar_dir)
    renderer.load_motion_data("data/avatar/ava001_1/idle_ava001_1.mot")
    
    print("=== ava001_1 座標分析 ===")
    print(f"ステージサイズ: {renderer.motion_data.stage_width}x{renderer.motion_data.stage_height}")
    print(f"キャンバスサイズ: 400x400")
    print()
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== フレーム0の全パーツ詳細 ===")
    for i, matrix in enumerate(frame_layers):
        print(f"Layer {i}: {matrix.mc_name}")
        print(f"  Matrix: tx={matrix.tx}, ty={matrix.ty}")
        print(f"  Transform: a={matrix.a:.3f}, b={matrix.b:.3f}, c={matrix.c:.3f}, d={matrix.d:.3f}")
        print(f"  Size/Offset: x={matrix.x}, y={matrix.y}, w={matrix.w}, h={matrix.h}")
        
        # アンカーポイント計算条件
        uses_dynamic_anchor = matrix.x < 0 and matrix.y < 0
        if uses_dynamic_anchor:
            anchor_x = matrix.x / matrix.w * -1
            anchor_y = 1 - matrix.y / matrix.h * -1
            print(f"  動的アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
        else:
            print(f"  デフォルトアンカー: (0.5, 0.5)")
        
        # アフィン変換位置
        transform_x = matrix.tx
        transform_y = -matrix.ty + renderer.motion_data.stage_height
        print(f"  Affine位置: ({transform_x}, {transform_y})")
        
        # キャンバス座標
        canvas_center_x = 200
        canvas_center_y = 200
        pos_x = canvas_center_x + transform_x - (renderer.motion_data.stage_width // 2)
        pos_y = canvas_center_y - (transform_y - (renderer.motion_data.stage_height // 2))
        print(f"  キャンバス座標: ({pos_x}, {pos_y})")
        
        # ar_right_handの詳細分析
        if matrix.mc_name == "ar_right_hand":
            print(f"  ★ ar_right_hand の詳細:")
            print(f"    回転角度: {matrix.b:.3f}, {matrix.c:.3f}")
            print(f"    スケール: {matrix.a:.3f}, {matrix.d:.3f}")
            import math
            # 回転角度計算
            angle_rad = math.atan2(matrix.b, matrix.a)
            angle_deg = math.degrees(angle_rad)
            print(f"    推定回転角度: {angle_deg:.1f}度")
        
        print()

if __name__ == "__main__":
    test_ava001_1()