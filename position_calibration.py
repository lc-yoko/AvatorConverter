#!/usr/bin/env python3
"""
リファレンス画像ベースの座標キャリブレーション

正しい表示結果から逆算して座標変換パラメータを求める
"""

def analyze_reference_positions():
    """参考画像から理想的なパーツ位置を分析"""
    
    # 参考画像での各パーツの理想的な位置（目視測定）
    # avator_001_1-pic.png (64x64程度の画像) での位置
    reference_positions = {
        'ef_shadow_m': (32, 58),      # 足元中央
        'bo_body': (32, 35),          # 胴体中央
        'fa_face': (32, 20),          # 顔中央
        'ar_right_hand': (45, 32),    # 剣の位置（右手から適切な距離）
        'ar_left': (20, 30),          # 左腕
        'ar_right': (44, 30),         # 右腕
        'le_left': (28, 45),          # 左脚
        'le_right': (36, 45),         # 右脚
    }
    
    return reference_positions

def calculate_calibration_factors():
    """実際のモーション座標と理想位置の関係から補正係数を計算"""
    
    from animation_player import AnimationRenderer
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    reference_pos = analyze_reference_positions()
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== 座標キャリブレーション分析 ===")
    
    calibration_data = {}
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        if part_name in reference_pos:
            # 元のtx, ty値
            original_tx = matrix.tx
            original_ty = matrix.ty
            
            # アフィン変換後の値
            transform_x = matrix.tx
            transform_y = -matrix.ty + renderer.motion_data.stage_height
            
            # 理想的な位置
            ideal_x, ideal_y = reference_pos[part_name]
            
            print(f"\n{part_name}:")
            print(f"  元座標: tx={original_tx}, ty={original_ty}")
            print(f"  変換後: ({transform_x}, {transform_y})")
            print(f"  理想位置: ({ideal_x}, {ideal_y})")
            
            # スケール400x400キャンバスでの理想位置
            canvas_ideal_x = ideal_x * (400 / 64)  # 64x64 -> 400x400
            canvas_ideal_y = ideal_y * (400 / 64)
            
            print(f"  キャンバス理想: ({canvas_ideal_x}, {canvas_ideal_y})")
            
            calibration_data[part_name] = {
                'transform': (transform_x, transform_y),
                'ideal': (canvas_ideal_x, canvas_ideal_y)
            }
    
    return calibration_data

if __name__ == "__main__":
    calibration_data = calculate_calibration_factors()
    
    # 補正式を提案
    print("\n=== 提案される補正式 ===")
    
    # 各パーツの変換座標と理想座標の関係を分析
    for part_name, data in calibration_data.items():
        tx, ty = data['transform']
        ix, iy = data['ideal']
        
        print(f"{part_name}: transform({tx}, {ty}) -> ideal({ix:.1f}, {iy:.1f})")