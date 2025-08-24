#!/usr/bin/env python3
"""
偏ったアンカーポイント処理の修正

fa_face, le系パーツで大きくずれたアンカーの処理を正確に実装
"""

from animation_player import AnimationRenderer
import math

def test_anchor_deviation_theory():
    """偏ったアンカーポイント処理の仮説検証"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== 偏ったアンカー処理仮説検証 ===")
    
    # 参考位置（64x64基準）
    reference_positions = {
        'fa_face': (32, 18),     # 顔は上の方
        'le_left': (28, 45),     # 左足
        'le_right': (36, 45),    # 右足  
    }
    
    problem_parts = ['fa_face', 'le_left', 'le_right']
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        if part_name not in problem_parts:
            continue
            
        print(f"\n=== {part_name} アンカー修正検証 ===")
        
        # 基本情報
        sprite_name = f"ava001_1_{part_name}"
        if sprite_name not in renderer.sprites:
            print(f"スプライト未発見: {sprite_name}")
            continue
            
        sprite_img = renderer.sprites[sprite_name]
        original_size = sprite_img.size
        
        # 動的アンカーの計算
        anchor_x = matrix.x / matrix.w * -1
        anchor_y = 1 - matrix.y / matrix.h * -1
        
        print(f"動的アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
        print(f"スプライトサイズ: {original_size}")
        
        # 現在の実装（修正済み回転考慮版）
        rotation_angle = math.atan2(matrix.b, matrix.a) * 180 / math.pi
        has_rotation = abs(rotation_angle) > 0.1
        
        # アンカーオフセット計算（回転前サイズ基準）
        orig_w, orig_h = original_size
        orig_offset_x = orig_w * (anchor_x - 0.5)
        orig_offset_y = orig_h * (anchor_y - 0.5)
        
        print(f"元サイズベースオフセット: ({orig_offset_x:.1f}, {orig_offset_y:.1f})")
        
        # 回転考慮オフセット
        if has_rotation:
            cos_r = math.cos(math.radians(rotation_angle))
            sin_r = math.sin(math.radians(rotation_angle))
            rotated_offset_x = orig_offset_x * cos_r - orig_offset_y * sin_r
            rotated_offset_y = orig_offset_x * sin_r + orig_offset_y * cos_r
            
            final_offset_x = rotated_offset_x
            final_offset_y = rotated_offset_y
            print(f"回転適用オフセット: ({rotated_offset_x:.1f}, {rotated_offset_y:.1f})")
        else:
            final_offset_x = orig_offset_x
            final_offset_y = orig_offset_y
            print(f"回転なしオフセット: ({orig_offset_x:.1f}, {orig_offset_y:.1f})")
        
        # 座標変換（現在の実装）
        stage_width = renderer.motion_data.stage_width
        stage_height = renderer.motion_data.stage_height
        
        # ステップ1: Cocos2D-X座標変換
        transform_x = matrix.tx  
        transform_y = -matrix.ty + stage_height
        
        # ステップ2: キャンバス中心基準に変換
        canvas_center_x = 200
        canvas_center_y = 200
        base_x = canvas_center_x + (transform_x - stage_width // 2)
        base_y = canvas_center_y - transform_y + (stage_height // 2)
        
        # ステップ3: アンカーオフセット適用
        pos_x = base_x - final_offset_x
        pos_y = base_y - final_offset_y
        
        # ステップ4: plistオフセット
        plist_offset_x, plist_offset_y = renderer._get_plist_offset(sprite_name)
        final_x = pos_x - plist_offset_x
        final_y = pos_y - plist_offset_y
        
        # 64x64スケールでの位置
        pos_64x = final_x * 64 / 400
        pos_64y = final_y * 64 / 400
        
        # 参考位置との比較
        ref_pos = reference_positions.get(part_name, (0, 0))
        diff_x = pos_64x - ref_pos[0]
        diff_y = pos_64y - ref_pos[1]
        
        print(f"最終位置(64x64): ({pos_64x:.1f}, {pos_64y:.1f})")
        print(f"参考位置: {ref_pos}")
        print(f"誤差: ({diff_x:.1f}, {diff_y:.1f})")
        
        # 仮説検証: アンカー計算式が間違っている？
        print(f"\n--- 別アンカー計算仮説 ---")
        
        # 仮説1: アンカー計算でY軸反転が不適切？
        alt_anchor_y = matrix.y / matrix.h * -1  # 1-... を除去
        alt_offset_y = orig_h * (alt_anchor_y - 0.5)
        print(f"仮説1 Y軸計算: anchor_y={alt_anchor_y:.3f}, offset={alt_offset_y:.1f}")
        
        # 仮説2: w, h の解釈が間違っている？ 
        # matrix.w/h は実際のスプライトサイズではなく、論理サイズかもしれない
        logical_w, logical_h = matrix.w, matrix.h
        logical_offset_x = logical_w * (anchor_x - 0.5)  
        logical_offset_y = logical_h * (anchor_y - 0.5)
        print(f"仮説2 論理サイズ: w={logical_w}, h={logical_h}")
        print(f"  論理オフセット: ({logical_offset_x:.1f}, {logical_offset_y:.1f})")

def propose_anchor_fixes():
    """アンカー修正案の提案"""
    
    print(f"\n=== アンカー修正案 ===")
    
    print("発見した問題:")
    print("1. 大きく偏ったアンカー(anchor != 0.5)で位置がずれる")
    print("2. 特にfa_faceでY=0.205、le系でY=0.78-0.83の偏り")
    print("3. 腕・体(中央アンカー)では修正済みで正確")
    
    print(f"\n修正案:")
    print("案1: アンカーY軸計算式の見直し")
    print("  現在: 1 - matrix.y/matrix.h * -1")
    print("  代替: matrix.y/matrix.h * -1")
    
    print(f"\n案2: matrix.w/h vs スプライト実サイズの使い分け")
    print("  現在: スプライト実サイズでオフセット計算") 
    print("  代替: matrix.w/hでオフセット計算")
    
    print(f"\n案3: パーツ種別別のアンカー処理")
    print("  顔パーツ: 特別なY基準計算")
    print("  脚パーツ: 足首基準での位置計算")

if __name__ == "__main__":
    test_anchor_deviation_theory()
    propose_anchor_fixes()
    
    print(f"\n=== 次の検証項目 ===")
    print("1. アンカーY軸計算式の変更テスト")
    print("2. matrix.w/hとスプライト実サイズの使い分けテスト")
    print("3. 修正効果の定量評価")