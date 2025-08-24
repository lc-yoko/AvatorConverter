#!/usr/bin/env python3
"""
座標分析：元実装の座標変換を数値で検証
"""

from animation_player import AnimationRenderer

def analyze_coordinates():
    """座標変換の詳細分析"""
    renderer = AnimationRenderer()
    
    # データ読み込み
    avatar_dir = "data/avatar/ava000_1"
    renderer.load_sprite_data(avatar_dir)
    renderer.load_motion_data(f"{avatar_dir}/idle_ava000_1.mot")
    
    print("=== 座標変換詳細分析 ===")
    print(f"ステージサイズ: {renderer.motion_data.stage_width}x{renderer.motion_data.stage_height}")
    print(f"キャンバスサイズ: 400x400")
    print()
    
    frame_layers = renderer.motion_data.frames[0]
    
    for i, matrix in enumerate(frame_layers[:5]):  # 最初の5レイヤー
        print(f"=== Layer {i}: {matrix.mc_name} ===")
        print(f"  Matrix: tx={matrix.tx}, ty={matrix.ty}")
        print(f"  Transform: a={matrix.a:.3f}, b={matrix.b:.3f}, c={matrix.c:.3f}, d={matrix.d:.3f}")
        
        if hasattr(matrix, 'x') and hasattr(matrix, 'y') and hasattr(matrix, 'w') and hasattr(matrix, 'h'):
            print(f"  Size/Offset: x={matrix.x}, y={matrix.y}, w={matrix.w}, h={matrix.h}")
        
        # 元実装のアフィン変換位置
        transform_x = matrix.tx
        transform_y = -matrix.ty + renderer.motion_data.stage_height
        print(f"  Affine位置: ({transform_x}, {transform_y})")
        
        # キャンバス座標
        canvas_center_x = 200
        canvas_center_y = 200
        pos_x = canvas_center_x + transform_x - (renderer.motion_data.stage_width // 2)
        pos_y = canvas_center_y - (transform_y - (renderer.motion_data.stage_height // 2))
        print(f"  キャンバス座標: ({pos_x}, {pos_y})")
        
        # 期待される位置の分析
        if matrix.mc_name == "ef_shadow_m":
            print(f"    → 影は足元、中央下あたりに配置されるべき")
        elif matrix.mc_name == "bo_body":
            print(f"    → 胴体は中央に配置されるべき")
        elif matrix.mc_name == "fa_face":
            print(f"    → 顔は胴体の上、中央上に配置されるべき")
        elif "wp_" in matrix.mc_name:
            print(f"    → 武器は手の位置から適切にオフセット")
        
        print()

if __name__ == "__main__":
    analyze_coordinates()