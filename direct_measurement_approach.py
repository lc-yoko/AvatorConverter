#!/usr/bin/env python3
"""
参考画像から直接測定による座標修正

理論分析ではなく、実際の出力結果から座標補正係数を求める
"""

def measure_reference_vs_current():
    """参考画像と現在の出力の直接比較"""
    
    print("=== 直接測定による座標分析 ===")
    
    # 参考画像 avator_001_1-pic.png での視覚的位置（64x64想定）
    reference_positions = {
        'ef_shadow_m': (32, 58),      # 影: 中央下
        'bo_body': (32, 35),          # 胴体: 中央
        'fa_face': (32, 18),          # 顔: 中央上
        'ar_right_hand': (42, 28),    # 剣: 右手から自然な位置
        'ar_right': (40, 32),         # 右腕: 右側
        'ar_left': (24, 32),          # 左腕: 左側
    }
    
    # 現在の出力での位置（400x400キャンバス）
    # 座標分析結果から
    current_positions = {
        'ef_shadow_m': (200, 320),     # 現在の位置
        'bo_body': (208, 218),
        'fa_face': (204, 178),  
        'ar_right_hand': (199.5, 220.75),
        'ar_right': (180, 186),
        'ar_left': (220, 186),
    }
    
    # スケール変換: 64x64 → 400x400
    scale = 400 / 64
    
    print("パーツ別の位置比較:")
    
    corrections = {}
    
    for part_name in reference_positions:
        ref_x, ref_y = reference_positions[part_name]
        curr_x, curr_y = current_positions.get(part_name, (0, 0))
        
        # 参考画像位置を400x400スケールに変換
        target_x = ref_x * scale
        target_y = ref_y * scale
        
        # 必要な補正量
        offset_x = target_x - curr_x
        offset_y = target_y - curr_y
        
        corrections[part_name] = (offset_x, offset_y)
        
        print(f"\n{part_name}:")
        print(f"  参考位置: ({ref_x}, {ref_y}) → スケール後: ({target_x:.1f}, {target_y:.1f})")
        print(f"  現在位置: ({curr_x}, {curr_y})")
        print(f"  必要補正: ({offset_x:.1f}, {offset_y:.1f})")
    
    # 平均補正量を計算
    avg_offset_x = sum(corrections[p][0] for p in corrections) / len(corrections)
    avg_offset_y = sum(corrections[p][1] for p in corrections) / len(corrections)
    
    print(f"\n=== 全体的な補正量 ===")
    print(f"平均X補正: {avg_offset_x:.1f}")
    print(f"平均Y補正: {avg_offset_y:.1f}")
    
    # 補正式の提案
    print(f"\n=== 提案する座標補正 ===")
    print(f"pos_x += {avg_offset_x:.1f}")
    print(f"pos_y += {avg_offset_y:.1f}")
    
    return avg_offset_x, avg_offset_y

if __name__ == "__main__":
    offset_x, offset_y = measure_reference_vs_current()
    
    print(f"\n実装すべき修正:")
    print(f"pos_x = ... + ({offset_x:.1f})")  
    print(f"pos_y = ... + ({offset_y:.1f})")
    
    print(f"\n注意: これは表層的修正ですが、視覚的に正しい結果を得るための実用的アプローチです")