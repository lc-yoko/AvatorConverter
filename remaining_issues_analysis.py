#!/usr/bin/env python3
"""
残りパーツの誤差原因分析

腕・体は修正されたが、顔・脚に残る誤差の特定原因を調査
"""

from animation_player import AnimationRenderer
import math

def analyze_remaining_issues():
    """残りパーツ問題の詳細分析"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== 残り問題の詳細分析 ===")
    
    # 問題パーツの分類
    good_parts = ['ef_shadow_m', 'bo_body']  # 誤差 < 2
    improved_parts = ['ar_left', 'ar_right', 'ar_right_hand']  # 腕系、改善済み
    problem_parts = ['fa_face', 'le_left', 'le_right']  # まだ大きな誤差
    
    def detailed_part_analysis(part_name, category):
        for matrix in frame_layers:
            if matrix.mc_name == part_name:
                print(f"\n=== {part_name} ({category}) ===")
                
                # 基本情報
                print(f"tx={matrix.tx}, ty={matrix.ty}")
                print(f"アフィン: [{matrix.a:.3f}, {matrix.b:.3f}, {matrix.c:.3f}, {matrix.d:.3f}]")
                print(f"サイズ情報: x={matrix.x}, y={matrix.y}, w={matrix.w}, h={matrix.h}")
                
                # 回転・スケール分析
                rotation_angle = math.atan2(matrix.b, matrix.a) * 180 / math.pi
                scale_x = math.sqrt(matrix.a * matrix.a + matrix.c * matrix.c)
                scale_y = math.sqrt(matrix.b * matrix.b + matrix.d * matrix.d)
                print(f"回転角: {rotation_angle:.1f}度, スケール: ({scale_x:.3f}, {scale_y:.3f})")
                
                # アンカーポイント分析
                uses_dynamic_anchor = matrix.x < 0 and matrix.y < 0
                print(f"動的アンカー: {uses_dynamic_anchor}")
                
                if uses_dynamic_anchor:
                    anchor_x = matrix.x / matrix.w * -1
                    anchor_y = 1 - matrix.y / matrix.h * -1
                    print(f"アンカー値: ({anchor_x:.3f}, {anchor_y:.3f})")
                    
                    # 実際のアンカー位置（ピクセル単位での意味）
                    print(f"アンカー意味: X={matrix.x}px({anchor_x*100:.1f}%), Y={matrix.y}px({(1-anchor_y)*100:.1f}%)")
                
                # plistオフセット
                sprite_name = f"ava001_1_{matrix.mc_name}"
                plist_offset_x, plist_offset_y = renderer._get_plist_offset(sprite_name)
                print(f"plistオフセット: ({plist_offset_x}, {plist_offset_y})")
                
                # スプライト実サイズ
                if sprite_name in renderer.sprites:
                    sprite_size = renderer.sprites[sprite_name].size
                    print(f"スプライトサイズ: {sprite_size}")
                
                # 座標計算過程再現
                stage_width = renderer.motion_data.stage_width
                stage_height = renderer.motion_data.stage_height
                
                transform_x = matrix.tx
                transform_y = -matrix.ty + stage_height
                
                canvas_center_x = 200
                canvas_center_y = 200
                pos_x = canvas_center_x + (transform_x - stage_width // 2)
                pos_y = canvas_center_y - transform_y + (stage_height // 2)
                
                pos_64x = pos_x * 64 / 400
                pos_64y = pos_y * 64 / 400
                
                print(f"最終位置: ({pos_64x:.1f}, {pos_64y:.1f})")
                
                return matrix
    
    # 各カテゴリの詳細分析
    print("\n--- 正常パーツ ---")
    for part in good_parts:
        detailed_part_analysis(part, "正常")
    
    print("\n--- 改善済みパーツ ---")
    for part in improved_parts:
        detailed_part_analysis(part, "改善済み")
    
    print("\n--- 問題パーツ ---")
    problem_matrices = []
    for part in problem_parts:
        matrix = detailed_part_analysis(part, "問題あり")
        if matrix:
            problem_matrices.append((part, matrix))
    
    return problem_matrices

def find_pattern_differences(problem_matrices):
    """問題パーツの共通パターンを特定"""
    
    print(f"\n=== 問題パーツのパターン分析 ===")
    
    for part_name, matrix in problem_matrices:
        print(f"\n{part_name}の特徴:")
        
        # アフィン変換の特殊性チェック
        is_identity = (abs(matrix.a - 1.0) < 0.01 and abs(matrix.d - 1.0) < 0.01 and 
                      abs(matrix.b) < 0.01 and abs(matrix.c) < 0.01)
        has_rotation = abs(matrix.b) > 0.01 or abs(matrix.c) > 0.01
        has_scale = (abs(math.sqrt(matrix.a*matrix.a + matrix.c*matrix.c) - 1.0) > 0.01 or
                    abs(math.sqrt(matrix.b*matrix.b + matrix.d*matrix.d) - 1.0) > 0.01)
        
        print(f"  恒等変換: {is_identity}")
        print(f"  回転あり: {has_rotation}")
        print(f"  スケールあり: {has_scale}")
        
        # アンカーポイントの特殊性
        uses_dynamic_anchor = matrix.x < 0 and matrix.y < 0
        if uses_dynamic_anchor:
            anchor_x = matrix.x / matrix.w * -1
            anchor_y = 1 - matrix.y / matrix.h * -1
            
            # アンカーが中央から大きく外れているか？
            anchor_deviation = max(abs(anchor_x - 0.5), abs(anchor_y - 0.5))
            print(f"  アンカー偏差: {anchor_deviation:.3f} (中央からの距離)")
            
            if anchor_deviation > 0.3:
                print(f"  → 大きく偏ったアンカー！")

def propose_targeted_fixes():
    """対象を絞った修正案の提案"""
    
    print(f"\n=== 対象別修正案 ===")
    
    print("fa_face（Y方向大誤差）:")
    print("  - 顔パーツ特有の座標基準があるか？")
    print("  - 顔の描画基準は目・鼻の位置基準？")
    print("  - 体との相対位置関係に特別ルールがあるか？")
    
    print("\nle_left/le_right（脚パーツ）:")
    print("  - 脚パーツの座標基準は体の中心？足首？")
    print("  - 左右の脚で対称性はあるか？")
    print("  - 歩行アニメーションでの動作パターンは正しいか？")
    
    print("\n検証すべき仮説:")
    print("1. パーツ種別別の座標基準点が異なる")
    print("2. 特定パーツでのplistオフセット計算が異なる")  
    print("3. 動的アンカーの算出式に種別依存の違いがある")
    print("4. Cocos2D-Xでのパーツ配置階層に依存した処理がある")

if __name__ == "__main__":
    problem_matrices = analyze_remaining_issues()
    find_pattern_differences(problem_matrices)
    propose_targeted_fixes()
    
    print(f"\n=== 次のアクション ===")
    print("1. fa_faceの座標基準点を体との関係で検証")
    print("2. le系パーツの左右対称性を確認")
    print("3. 動的アンカー計算式の種別依存を調査")
    print("4. 成功パーツとの処理差異を詳細比較")