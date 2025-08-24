#!/usr/bin/env python3
"""
回転とアンカーポイント処理の相互作用分析

回転があるパーツで誤差が生じる根本原因を特定
"""

from animation_player import AnimationRenderer
import math

def analyze_rotation_anchor_interaction():
    """回転とアンカーポイント処理の相互作用を詳細分析"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== 回転・アンカー相互作用分析 ===")
    
    # テスト対象パーツ
    test_parts = {
        'ef_shadow_m': {'expected_accurate': True, 'has_rotation': False},
        'bo_body': {'expected_accurate': True, 'has_rotation': False},
        'ar_right': {'expected_accurate': False, 'has_rotation': True},
        'ar_right_hand': {'expected_accurate': False, 'has_rotation': True},
        'fa_face': {'expected_accurate': False, 'has_rotation': False, 'special_anchor': True},
    }
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        if part_name not in test_parts:
            continue
            
        print(f"\n=== {part_name} ===")
        
        # 基本情報
        has_rotation = abs(matrix.b) > 0.01 or abs(matrix.c) > 0.01
        rotation_angle = math.atan2(matrix.b, matrix.a) * 180 / math.pi
        
        print(f"回転あり: {has_rotation}, 角度: {rotation_angle:.1f}度")
        
        # 現在の実装での処理を再現
        sprite_name = f"ava001_1_{part_name}"
        if sprite_name in renderer.sprites:
            sprite_img = renderer.sprites[sprite_name]
            original_size = sprite_img.size
            
            # 1. 回転処理
            if abs(rotation_angle) > 0.1:
                # PIL回転 (expand=True)
                rotated_size = get_rotated_size(original_size, rotation_angle)
                print(f"元サイズ: {original_size}, 回転後サイズ: {rotated_size}")
            else:
                rotated_size = original_size
                print(f"回転なし、サイズ: {original_size}")
            
            # 2. アンカーポイント計算
            uses_dynamic_anchor = matrix.x < 0 and matrix.y < 0
            if uses_dynamic_anchor:
                anchor_x = matrix.x / matrix.w * -1
                anchor_y = 1 - matrix.y / matrix.h * -1
                print(f"動的アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
                
                # 3. アンカーオフセット計算 (現在の実装)
                img_w, img_h = rotated_size  # ここが問題？
                offset_x = img_w * (anchor_x - 0.5)
                offset_y = img_h * (anchor_y - 0.5)
                print(f"現在の実装でのオフセット: ({offset_x:.1f}, {offset_y:.1f})")
                
                # 4. 正しいオフセット計算の仮説
                # 仮説1: 回転前のサイズでアンカー計算すべき？
                orig_offset_x = original_size[0] * (anchor_x - 0.5)
                orig_offset_y = original_size[1] * (anchor_y - 0.5)
                print(f"仮説1(元サイズ基準): ({orig_offset_x:.1f}, {orig_offset_y:.1f})")
                
                # 仮説2: 回転を考慮したアンカー補正
                if has_rotation:
                    cos_r = math.cos(math.radians(rotation_angle))
                    sin_r = math.sin(math.radians(rotation_angle))
                    # 回転行列でオフセットを変換
                    rotated_offset_x = orig_offset_x * cos_r - orig_offset_y * sin_r
                    rotated_offset_y = orig_offset_x * sin_r + orig_offset_y * cos_r
                    print(f"仮説2(回転考慮): ({rotated_offset_x:.1f}, {rotated_offset_y:.1f})")
            else:
                print("動的アンカーなし（中央アンカー）")

def get_rotated_size(size, angle_deg):
    """回転後のサイズを計算（PIL.rotate(expand=True)相当）"""
    w, h = size
    angle_rad = math.radians(abs(angle_deg))
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    
    # 回転後の境界ボックス
    new_w = int(w * cos_a + h * sin_a)
    new_h = int(w * sin_a + h * cos_a)
    
    return (new_w, new_h)

def test_cocos2dx_anchor_behavior():
    """Cocos2D-Xのアンカー動作を推測"""
    
    print(f"\n=== Cocos2D-Xアンカー動作推測 ===")
    
    print("Cocos2D-Xでは:")
    print("1. CCSprite::setAnchorPoint() でアンカー設定")
    print("2. CCSprite::setAdditionalTransform() でアフィン変換適用")
    print("3. 変換は描画時に統合される")
    
    print(f"\n重要: Cocos2D-Xでは変換が統合されるため、")
    print("アンカーポイント設定 → 回転適用 の順序で処理される")
    print("しかし現在の実装では:")
    print("回転適用 → アンカーオフセット計算 の順序")
    print("この順序の違いが誤差の原因かもしれない")

def propose_fix():
    """修正案の提案"""
    
    print(f"\n=== 修正案 ===")
    
    print("修正案1: アンカー計算を回転前に実行")
    print("- 元サイズでアンカーオフセットを計算")
    print("- 回転と同時にオフセットも回転")
    
    print(f"\n修正案2: Cocos2D-Xの統合変換を再現")
    print("- アフィン変換行列に位置・回転・アンカーを統合")
    print("- PIL.transform() で一括適用")
    
    print(f"\n修正案3: 段階的検証")
    print("- まず回転なしパーツで正確性を確認")
    print("- 次に回転ありパーツの修正を実施")

if __name__ == "__main__":
    analyze_rotation_anchor_interaction()
    test_cocos2dx_anchor_behavior()
    propose_fix()
    
    print(f"\n=== 次のステップ ===")
    print("1. 修正案1を実装してテスト")
    print("2. ar_rightで結果を検証")  
    print("3. 全パーツに適用して精度評価")