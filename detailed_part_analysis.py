#!/usr/bin/env python3
"""
パーツ種別による処理差異の詳細分析

正確なパーツと誤差があるパーツの違いを徹底的に調査
"""

from animation_player import AnimationRenderer

def analyze_part_differences():
    """正確なパーツと誤差があるパーツの詳細比較"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    # パーツを分類
    accurate_parts = ['ef_shadow_m', 'bo_body']  # 誤差小
    arm_parts = ['ar_left', 'ar_right', 'ar_right_hand']  # X方向誤差
    face_parts = ['fa_face']  # Y方向誤差
    
    print("=== パーツ詳細比較分析 ===")
    
    def analyze_part_details(part_list, category_name):
        print(f"\n--- {category_name} ---")
        for matrix in frame_layers:
            if matrix.mc_name in part_list:
                print(f"\n{matrix.mc_name}:")
                print(f"  tx={matrix.tx}, ty={matrix.ty}")
                print(f"  アフィン: a={matrix.a:.3f}, b={matrix.b:.3f}, c={matrix.c:.3f}, d={matrix.d:.3f}")
                print(f"  サイズ/オフセット: x={matrix.x}, y={matrix.y}, w={matrix.w}, h={matrix.h}")
                
                # アンカーポイント条件
                uses_dynamic_anchor = matrix.x < 0 and matrix.y < 0
                print(f"  動的アンカー使用: {uses_dynamic_anchor}")
                
                if uses_dynamic_anchor:
                    anchor_x = matrix.x / matrix.w * -1
                    anchor_y = 1 - matrix.y / matrix.h * -1
                    print(f"  アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
                
                # plistのoffset情報
                sprite_name = f"ava001_1_{matrix.mc_name}"
                plist_offset_x, plist_offset_y = renderer._get_plist_offset(sprite_name)
                print(f"  plistオフセット: ({plist_offset_x}, {plist_offset_y})")
                
                # 回転角度
                import math
                if matrix.b != 0 or matrix.c != 0:
                    angle_rad = math.atan2(matrix.b, matrix.a)
                    angle_deg = math.degrees(angle_rad)
                    print(f"  推定回転角度: {angle_deg:.1f}度")
    
    analyze_part_details(accurate_parts, "正確なパーツ")
    analyze_part_details(arm_parts, "X方向誤差パーツ") 
    analyze_part_details(face_parts, "Y方向誤差パーツ")

def analyze_transformation_differences():
    """変換処理の違いを詳細分析"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print(f"\n=== アフィン変換詳細分析 ===")
    
    # 各パーツの変換行列の特徴を分析
    for matrix in frame_layers:
        if matrix.mc_name in ['ef_shadow_m', 'bo_body', 'ar_right', 'ar_left', 'fa_face', 'ar_right_hand']:
            print(f"\n{matrix.mc_name}:")
            
            # 元実装のアフィン変換行列
            cocos_a = matrix.a
            cocos_b = -matrix.b
            cocos_c = -matrix.c  
            cocos_d = matrix.d
            cocos_tx = matrix.tx
            cocos_ty = -matrix.ty + 300  # stage_height
            
            print(f"  Cocos2D-X行列: [{cocos_a:.3f}, {cocos_b:.3f}, {cocos_tx:.1f}]")
            print(f"                  [{cocos_c:.3f}, {cocos_d:.3f}, {cocos_ty:.1f}]")
            
            # スケール・回転の分解
            import math
            scale_x = math.sqrt(cocos_a * cocos_a + cocos_c * cocos_c)
            scale_y = math.sqrt(cocos_b * cocos_b + cocos_d * cocos_d)
            rotation = math.atan2(cocos_b, cocos_a) * 180 / math.pi
            
            print(f"  スケール: ({scale_x:.3f}, {scale_y:.3f})")
            print(f"  回転: {rotation:.1f}度")
            
            # 変換の種類を特定
            is_identity = abs(cocos_a - 1.0) < 0.01 and abs(cocos_d - 1.0) < 0.01 and abs(cocos_b) < 0.01 and abs(cocos_c) < 0.01
            is_rotated = abs(cocos_b) > 0.01 or abs(cocos_c) > 0.01
            is_scaled = abs(scale_x - 1.0) > 0.01 or abs(scale_y - 1.0) > 0.01
            
            print(f"  変換タイプ: 恒等={is_identity}, 回転={is_rotated}, スケール={is_scaled}")

def hypothesis_testing():
    """仮説の検証"""
    
    print(f"\n=== 仮説検証 ===")
    
    print("仮説1: アンカーポイント処理の違い")
    print("  - 正確なパーツは動的アンカーを使わない？")
    print("  - 誤差があるパーツは動的アンカーの計算が間違っている？")
    
    print("\n仮説2: 回転処理の違い") 
    print("  - 回転があるパーツで誤差が大きい？")
    print("  - 回転角度の計算方法が間違っている？")
    
    print("\n仮説3: plistオフセットの適用違い")
    print("  - 特定のパーツでoffset適用が不適切？")
    print("  - 座標系の違いでoffset方向が逆転？")
    
    print("\n仮説4: 座標基準の違い")
    print("  - パーツ種別で座標基準点が異なる？")
    print("  - mainNode内での配置ルールが複数ある？")

if __name__ == "__main__":
    analyze_part_differences()
    analyze_transformation_differences() 
    hypothesis_testing()
    
    print(f"\n=== 次の検証項目 ===")
    print("1. 動的アンカーポイント計算の検証")
    print("2. 回転角度計算の検証")
    print("3. plistオフセット適用方向の検証")
    print("4. 座標基準点の違いの特定")