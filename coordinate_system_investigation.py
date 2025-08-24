#!/usr/bin/env python3
"""
座標系変換処理の根本問題調査

Cocos2D-XからTkinter/PIL座標系への変換で残る問題を特定
"""

from animation_player import AnimationRenderer
import math

def investigate_coordinate_transform():
    """座標系変換の詳細調査"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    stage_width = renderer.motion_data.stage_width
    stage_height = renderer.motion_data.stage_height
    
    print("=== 座標系変換詳細調査 ===")
    print(f"ステージサイズ: {stage_width}x{stage_height}")
    print("現在の変換処理:")
    print("1. transform_x = matrix.tx")
    print("2. transform_y = -matrix.ty + stage_height")
    print("3. base_x = 200 + (transform_x - stage_width//2)")
    print("4. base_y = 200 - transform_y + (stage_height//2)")
    print("")
    
    # 問題パーツでの詳細変換追跡
    problem_parts = ['fa_face', 'le_left', 'le_right']
    reference_positions = {
        'fa_face': (32, 18),
        'le_left': (28, 45), 
        'le_right': (36, 45),
    }
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        if part_name not in problem_parts:
            continue
            
        print(f"\n=== {part_name} 変換詳細 ===")
        print(f"元データ: tx={matrix.tx}, ty={matrix.ty}")
        
        # ステップバイステップ変換
        step1_tx = matrix.tx
        step1_ty = matrix.ty
        print(f"Step1 元座標: ({step1_tx}, {step1_ty})")
        
        step2_transform_x = matrix.tx
        step2_transform_y = -matrix.ty + stage_height
        print(f"Step2 Cocos変換: ({step2_transform_x}, {step2_transform_y})")
        
        step3_base_x = 200 + (step2_transform_x - stage_width // 2)
        step3_base_y = 200 - step2_transform_y + (stage_height // 2)
        print(f"Step3 基準位置: ({step3_base_x}, {step3_base_y})")
        
        # アンカーオフセット計算
        sprite_name = f"ava001_1_{part_name}"
        if sprite_name in renderer.sprites:
            sprite_img = renderer.sprites[sprite_name]
            
            # 動的アンカー
            if matrix.x < 0 and matrix.y < 0:
                anchor_x = matrix.x / matrix.w * -1
                anchor_y = 1 - matrix.y / matrix.h * -1
                print(f"動的アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
                
                # 回転あり/なしでオフセット計算
                rotation_angle = math.atan2(matrix.b, matrix.a) * 180 / math.pi
                has_rotation = abs(rotation_angle) > 0.1
                
                orig_w, orig_h = sprite_img.size
                orig_offset_x = orig_w * (anchor_x - 0.5)
                orig_offset_y = orig_h * (anchor_y - 0.5)
                
                if has_rotation:
                    cos_r = math.cos(math.radians(rotation_angle))
                    sin_r = math.sin(math.radians(rotation_angle))
                    final_offset_x = orig_offset_x * cos_r - orig_offset_y * sin_r
                    final_offset_y = orig_offset_x * sin_r + orig_offset_y * cos_r
                    print(f"回転適用オフセット: ({final_offset_x:.1f}, {final_offset_y:.1f})")
                else:
                    final_offset_x = orig_offset_x
                    final_offset_y = orig_offset_y
                    print(f"回転なしオフセット: ({final_offset_x:.1f}, {final_offset_y:.1f})")
                
                # アンカーオフセット適用
                step4_anchor_x = step3_base_x - final_offset_x
                step4_anchor_y = step3_base_y - final_offset_y
                print(f"Step4 アンカー適用: ({step4_anchor_x:.1f}, {step4_anchor_y:.1f})")
            else:
                step4_anchor_x = step3_base_x
                step4_anchor_y = step3_base_y
                print(f"中央アンカー: ({step4_anchor_x}, {step4_anchor_y})")
            
            # plistオフセット
            plist_offset_x, plist_offset_y = renderer._get_plist_offset(sprite_name)
            step5_final_x = step4_anchor_x - plist_offset_x
            step5_final_y = step4_anchor_y - plist_offset_y
            print(f"Step5 plist適用: ({step5_final_x:.1f}, {step5_final_y:.1f})")
            
            # 64x64スケール
            pos_64x = step5_final_x * 64 / 400
            pos_64y = step5_final_y * 64 / 400
            print(f"最終64x64: ({pos_64x:.1f}, {pos_64y:.1f})")
            
            # 参考位置との誤差
            ref_pos = reference_positions[part_name]
            diff_x = pos_64x - ref_pos[0]
            diff_y = pos_64y - ref_pos[1]
            print(f"参考位置: {ref_pos}, 誤差: ({diff_x:.1f}, {diff_y:.1f})")

def investigate_alternative_transforms():
    """代替変換方式の調査"""
    
    print(f"\n=== 代替変換方式調査 ===")
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    stage_width = renderer.motion_data.stage_width
    stage_height = renderer.motion_data.stage_height
    
    print("仮説: base_y計算が間違っている可能性")
    print("現在: base_y = 200 - transform_y + (stage_height // 2)")
    print("代替1: base_y = 200 + transform_y - (stage_height // 2)")  # Y軸反転の別解釈
    print("代替2: base_y = 200 - (transform_y - stage_height // 2)")  # 括弧の位置変更
    print("")
    
    problem_parts = ['fa_face', 'le_left', 'le_right']
    reference_positions = {
        'fa_face': (32, 18),
        'le_left': (28, 45),
        'le_right': (36, 45),
    }
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        if part_name not in problem_parts:
            continue
            
        print(f"\n--- {part_name} 代替変換テスト ---")
        
        # 基本変換
        transform_x = matrix.tx
        transform_y = -matrix.ty + stage_height
        
        # 現在の方式
        current_base_x = 200 + (transform_x - stage_width // 2)
        current_base_y = 200 - transform_y + (stage_height // 2)
        
        # 代替方式1
        alt1_base_x = 200 + (transform_x - stage_width // 2)
        alt1_base_y = 200 + transform_y - (stage_height // 2)
        
        # 代替方式2
        alt2_base_x = 200 + (transform_x - stage_width // 2)
        alt2_base_y = 200 - (transform_y - stage_height // 2)
        
        print(f"現在の基準位置: ({current_base_x}, {current_base_y})")
        print(f"代替1の基準位置: ({alt1_base_x}, {alt1_base_y})")
        print(f"代替2の基準位置: ({alt2_base_x}, {alt2_base_y})")
        
        # それぞれの64x64スケール結果（簡易版、アンカー無視）
        current_64x = current_base_x * 64 / 400
        current_64y = current_base_y * 64 / 400
        
        alt1_64x = alt1_base_x * 64 / 400
        alt1_64y = alt1_base_y * 64 / 400
        
        alt2_64x = alt2_base_x * 64 / 400
        alt2_64y = alt2_base_y * 64 / 400
        
        ref_pos = reference_positions[part_name]
        
        print(f"現在誤差: ({current_64x - ref_pos[0]:.1f}, {current_64y - ref_pos[1]:.1f})")
        print(f"代替1誤差: ({alt1_64x - ref_pos[0]:.1f}, {alt1_64y - ref_pos[1]:.1f})")
        print(f"代替2誤差: ({alt2_64x - ref_pos[0]:.1f}, {alt2_64y - ref_pos[1]:.1f})")

if __name__ == "__main__":
    investigate_coordinate_transform()
    investigate_alternative_transforms()
    
    print(f"\n=== 調査結論 ===")
    print("1. 座標変換の各ステップで累積誤差が発生")
    print("2. 特にY軸変換処理に根本問題がある可能性")
    print("3. アンカーオフセットの適用方向・タイミングを検証要")