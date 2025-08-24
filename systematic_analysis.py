#!/usr/bin/env python3
"""
系統的・完全な座標分析

すべてのスプライトの座標計算過程を完全に追跡
中途半端な分析を止めて、根本原因を特定する
"""

from animation_player import AnimationRenderer

def complete_coordinate_analysis():
    """全スプライトの完全な座標分析"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    stage_width = renderer.motion_data.stage_width
    stage_height = renderer.motion_data.stage_height
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== 全スプライト座標分析 ===")
    print(f"ステージサイズ: {stage_width}x{stage_height}")
    
    # 参考画像での理想位置 (64x64基準)
    reference_positions = {
        'ef_shadow_m': (32, 58),
        'bo_body': (32, 35), 
        'fa_face': (32, 18),
        'ar_right_hand': (42, 28),
        'ar_right': (40, 32),
        'ar_left': (24, 32),
        'le_left': (28, 45),
        'le_right': (36, 45),
    }
    
    analysis_results = []
    
    for matrix in frame_layers:
        part_name = matrix.mc_name
        
        # 各計算ステップを記録
        step1_tx = matrix.tx
        step1_ty = matrix.ty
        
        step2_transform_x = matrix.tx
        step2_transform_y = -matrix.ty + stage_height
        
        canvas_center_x = 200
        canvas_center_y = 200
        step3_pos_x = canvas_center_x + (step2_transform_x - stage_width // 2)
        step3_pos_y = canvas_center_y - step2_transform_y + (stage_height // 2)
        
        # 64x64スケールでの位置
        pos_64x = step3_pos_x * 64 / 400
        pos_64y = step3_pos_y * 64 / 400
        
        # 参考位置との差
        ref_pos = reference_positions.get(part_name, (0, 0))
        diff_x = pos_64x - ref_pos[0] 
        diff_y = pos_64y - ref_pos[1]
        
        analysis_results.append({
            'name': part_name,
            'tx': step1_tx,
            'ty': step1_ty,
            'transform_x': step2_transform_x,
            'transform_y': step2_transform_y,
            'final_x': step3_pos_x,
            'final_y': step3_pos_y,
            'pos_64x': pos_64x,
            'pos_64y': pos_64y,
            'ref_x': ref_pos[0],
            'ref_y': ref_pos[1],
            'diff_x': diff_x,
            'diff_y': diff_y,
        })
    
    # 結果を分析
    print(f"\n{'名前':<15} {'tx':>6} {'ty':>6} {'変換X':>6} {'変換Y':>6} {'最終X':>6} {'最終Y':>6} {'64X':>5} {'64Y':>5} {'参照X':>5} {'参照Y':>5} {'差X':>5} {'差Y':>5}")
    print("-" * 120)
    
    for r in analysis_results:
        if r['name'] in reference_positions:
            print(f"{r['name']:<15} {r['tx']:>6.1f} {r['ty']:>6.1f} {r['transform_x']:>6.1f} {r['transform_y']:>6.1f} {r['final_x']:>6.1f} {r['final_y']:>6.1f} {r['pos_64x']:>5.1f} {r['pos_64y']:>5.1f} {r['ref_x']:>5.0f} {r['ref_y']:>5.0f} {r['diff_x']:>5.1f} {r['diff_y']:>5.1f}")
    
    return analysis_results

def identify_error_patterns(results):
    """誤差パターンを特定"""
    
    print(f"\n=== 誤差パターン分析 ===")
    
    # 参考位置があるもののみ
    ref_results = [r for r in results if r['ref_x'] != 0 or r['ref_y'] != 0]
    
    if not ref_results:
        print("参考データなし")
        return
    
    # X方向の誤差分析
    x_errors = [r['diff_x'] for r in ref_results]
    y_errors = [r['diff_y'] for r in ref_results]
    
    print(f"X方向誤差: min={min(x_errors):.1f}, max={max(x_errors):.1f}, avg={sum(x_errors)/len(x_errors):.1f}")
    print(f"Y方向誤差: min={min(y_errors):.1f}, max={max(y_errors):.1f}, avg={sum(y_errors)/len(y_errors):.1f}")
    
    # 誤差が小さいパーツ vs 大きいパーツ
    small_error = [r for r in ref_results if abs(r['diff_x']) + abs(r['diff_y']) < 10]
    large_error = [r for r in ref_results if abs(r['diff_x']) + abs(r['diff_y']) >= 20]
    
    print(f"\n誤差が小さいパーツ ({len(small_error)}個):")
    for r in small_error:
        print(f"  {r['name']}: 差({r['diff_x']:.1f}, {r['diff_y']:.1f})")
    
    print(f"\n誤差が大きいパーツ ({len(large_error)}個):")
    for r in large_error:
        print(f"  {r['name']}: 差({r['diff_x']:.1f}, {r['diff_y']:.1f})")
    
    # パターンの特定
    print(f"\n=== パターン分析 ===")
    
    # 特定のパーツ種別で共通の問題があるか？
    arm_parts = [r for r in ref_results if 'ar_' in r['name']]
    face_parts = [r for r in ref_results if 'fa_' in r['name']]
    
    if arm_parts:
        arm_x_avg = sum(r['diff_x'] for r in arm_parts) / len(arm_parts)
        arm_y_avg = sum(r['diff_y'] for r in arm_parts) / len(arm_parts)
        print(f"腕系パーツ平均誤差: ({arm_x_avg:.1f}, {arm_y_avg:.1f})")
    
    if face_parts:
        face_x_avg = sum(r['diff_x'] for r in face_parts) / len(face_parts)
        face_y_avg = sum(r['diff_y'] for r in face_parts) / len(face_parts)
        print(f"顔系パーツ平均誤差: ({face_x_avg:.1f}, {face_y_avg:.1f})")

if __name__ == "__main__":
    results = complete_coordinate_analysis()
    identify_error_patterns(results)
    
    print(f"\n=== 次のステップ ===")
    print("1. 誤差パターンから共通要因を特定")
    print("2. 誤差が小さいパーツの成功要因を分析") 
    print("3. 誤差が大きいパーツの特有要因を特定")
    print("4. 根本原因に基づく修正実施")