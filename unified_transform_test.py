#!/usr/bin/env python3
"""
Cocos2D-X統合変換方式のテスト

アフィン変換行列による統合処理を再現
"""

from animation_player import AnimationRenderer
import math

def test_unified_affine_transform():
    """Cocos2D-X風の統合アフィン変換テスト"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    stage_width = renderer.motion_data.stage_width
    stage_height = renderer.motion_data.stage_height
    
    print("=== Cocos2D-X統合変換テスト ===")
    print("SwfAnimNode.cppのアフィン変換:")
    print("CCAffineTransform affineTransform = __CCAffineTransformMake(")
    print("    matrix->getA(), -matrix->getB(),")
    print("    -matrix->getC(), matrix->getD(),")
    print("    matrix->getTx(),")
    print("    -matrix->getTy()+swfMotionData->getStageHeight()")
    print(");")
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
            
        print(f"\n=== {part_name} 統合変換テスト ===")
        
        # Cocos2D-Xアフィン変換行列の構築
        cocos_a = matrix.a
        cocos_b = -matrix.b
        cocos_c = -matrix.c
        cocos_d = matrix.d
        cocos_tx = matrix.tx
        cocos_ty = -matrix.ty + stage_height
        
        print(f"Cocos変換行列:")
        print(f"  [{cocos_a:.3f}  {cocos_b:.3f}  {cocos_tx:.1f}]")
        print(f"  [{cocos_c:.3f}  {cocos_d:.3f}  {cocos_ty:.1f}]")
        print(f"  [0.000  0.000  1.000]")
        
        # スプライトの基準点（アンカーポイント考慮前）
        sprite_name = f"ava001_1_{part_name}"
        if sprite_name not in renderer.sprites:
            continue
            
        sprite_img = renderer.sprites[sprite_name]
        sprite_w, sprite_h = sprite_img.size
        
        # アンカーポイント計算
        if matrix.x < 0 and matrix.y < 0:
            anchor_x = matrix.x / matrix.w * -1
            anchor_y = 1 - matrix.y / matrix.h * -1
            print(f"動的アンカー: ({anchor_x:.3f}, {anchor_y:.3f})")
            
            # スプライト中心からアンカーポイントへのオフセット
            # Cocos2D-Xではスプライト座標系で計算
            anchor_offset_x = sprite_w * (anchor_x - 0.5)
            anchor_offset_y = sprite_h * (anchor_y - 0.5) 
            print(f"アンカーオフセット: ({anchor_offset_x:.1f}, {anchor_offset_y:.1f})")
            
            # アンカーポイントを原点とした変換
            # 1. アンカーポイントが原点になるように移動
            # 2. アフィン変換適用
            # 3. ステージ座標系に配置
            
            # アフィン変換行列でアンカーオフセットも変換
            transformed_offset_x = cocos_a * anchor_offset_x + cocos_b * anchor_offset_y
            transformed_offset_y = cocos_c * anchor_offset_x + cocos_d * anchor_offset_y
            print(f"変換後オフセット: ({transformed_offset_x:.1f}, {transformed_offset_y:.1f})")
            
            # 最終位置 = 変換位置 - 変換後アンカーオフセット
            final_cocos_x = cocos_tx - transformed_offset_x
            final_cocos_y = cocos_ty - transformed_offset_y
        else:
            # 中央アンカー
            final_cocos_x = cocos_tx
            final_cocos_y = cocos_ty
            print("中央アンカー使用")
        
        print(f"Cocos最終位置: ({final_cocos_x:.1f}, {final_cocos_y:.1f})")
        
        # Tkinter座標系への変換
        # Cocos2D-X: 左下原点 → Tkinter: 左上原点
        canvas_center_x = 200
        canvas_center_y = 200
        
        # ステージ中央を基準とした相対位置
        relative_x = final_cocos_x - stage_width // 2
        relative_y = final_cocos_y - stage_height // 2
        
        # キャンバス中央基準での位置
        tkinter_x = canvas_center_x + relative_x
        tkinter_y = canvas_center_y - relative_y  # Y軸反転
        
        print(f"Tkinter位置: ({tkinter_x:.1f}, {tkinter_y:.1f})")
        
        # plistオフセット適用
        plist_offset_x, plist_offset_y = renderer._get_plist_offset(sprite_name)
        final_x = tkinter_x - plist_offset_x
        final_y = tkinter_y - plist_offset_y
        print(f"plist適用後: ({final_x:.1f}, {final_y:.1f})")
        
        # 64x64スケール
        pos_64x = final_x * 64 / 400
        pos_64y = final_y * 64 / 400
        print(f"64x64位置: ({pos_64x:.1f}, {pos_64y:.1f})")
        
        # 誤差計算
        ref_pos = reference_positions[part_name]
        diff_x = pos_64x - ref_pos[0]
        diff_y = pos_64y - ref_pos[1]
        print(f"参考位置: {ref_pos}")
        print(f"誤差: ({diff_x:.1f}, {diff_y:.1f})")

def compare_current_vs_unified():
    """現在の実装と統合変換の比較"""
    
    print(f"\n=== 実装比較 ===")
    print("現在の分離型実装:")
    print("1. 座標変換: transform_x/y計算")
    print("2. 基準位置: base_x/y計算") 
    print("3. アンカー適用: オフセット減算")
    print("4. plist適用: オフセット減算")
    
    print(f"\n統合変換実装:")
    print("1. アフィン変換行列構築")
    print("2. アンカーオフセットもアフィン変換")
    print("3. 変換済み位置 - 変換済みオフセット")
    print("4. 座標系変換とplist適用")
    
    print(f"\n期待される改善:")
    print("- 回転時のアンカー処理がより正確")
    print("- Cocos2D-Xの実際の処理順序に準拠")
    print("- 累積誤差の軽減")

if __name__ == "__main__":
    test_unified_affine_transform()
    compare_current_vs_unified()
    
    print(f"\n=== 次のアクション ===")
    print("1. 統合変換方式の効果を検証")
    print("2. 改善があれば実装に適用")
    print("3. 全パーツでの精度確認")