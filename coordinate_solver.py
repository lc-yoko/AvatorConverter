#!/usr/bin/env python3
"""
座標変換の最適化ソルバー

キャリブレーションデータから最適な変換パラメータを求める
"""

import numpy as np

def solve_transformation():
    """線形変換パラメータを最小二乗法で求める"""
    
    # キャリブレーションデータ (transform_x, transform_y) -> (ideal_x, ideal_y)
    calibration_data = [
        # (transform_x, transform_y, ideal_x, ideal_y)
        (150.0, 30.0, 200.0, 362.5),      # ef_shadow_m
        (172.0, 108.0, 175.0, 281.25),    # le_left
        (144.0, 108.0, 225.0, 281.25),    # le_right
        (170.0, 164.0, 125.0, 187.5),     # ar_left
        (158.0, 132.0, 200.0, 218.75),    # bo_body
        (154.0, 172.0, 200.0, 125.0),     # fa_face
        (130.0, 164.0, 275.0, 187.5),     # ar_right
        (149.5, 129.25, 281.25, 200.0),   # ar_right_hand
    ]
    
    # 変換式: ideal_x = a*transform_x + b*transform_y + c
    #         ideal_y = d*transform_x + e*transform_y + f
    
    # 行列形式で表現
    # [transform_x, transform_y, 1] * [a, d]  = [ideal_x]
    #                                [b, e]    [ideal_y]
    #                                [c, f]
    
    A = []
    B = []
    
    for tx, ty, ix, iy in calibration_data:
        A.append([tx, ty, 1])
        B.append([ix, iy])
    
    A = np.array(A)
    B = np.array(B)
    
    # 最小二乗解を求める
    # X = (A^T * A)^(-1) * A^T * B
    X = np.linalg.lstsq(A, B, rcond=None)[0]
    
    print("=== 最適化された変換パラメータ ===")
    print(f"ideal_x = {X[0,0]:.6f} * transform_x + {X[1,0]:.6f} * transform_y + {X[2,0]:.6f}")
    print(f"ideal_y = {X[0,1]:.6f} * transform_x + {X[1,1]:.6f} * transform_y + {X[2,1]:.6f}")
    
    # 検証
    print("\n=== 変換結果の検証 ===")
    for i, (tx, ty, expected_x, expected_y) in enumerate(calibration_data):
        predicted_x = X[0,0] * tx + X[1,0] * ty + X[2,0]
        predicted_y = X[0,1] * tx + X[1,1] * ty + X[2,1]
        
        error_x = abs(predicted_x - expected_x)
        error_y = abs(predicted_y - expected_y)
        
        print(f"Data {i}: 予測({predicted_x:.1f}, {predicted_y:.1f}) vs 期待({expected_x}, {expected_y}) 誤差({error_x:.1f}, {error_y:.1f})")
    
    return X

def generate_python_code(X):
    """最適化されたパラメータでPythonコードを生成"""
    
    code = f"""
# 最適化された座標変換関数
def optimized_coordinate_transform(matrix, canvas_width=400, canvas_height=400):
    # アフィン変換
    transform_x = matrix.tx
    transform_y = -matrix.ty + stage_height  # stage_height = 300
    
    # 最適化された線形変換
    ideal_x = {X[0,0]:.6f} * transform_x + {X[1,0]:.6f} * transform_y + {X[2,0]:.6f}
    ideal_y = {X[0,1]:.6f} * transform_x + {X[1,1]:.6f} * transform_y + {X[2,1]:.6f}
    
    return ideal_x, ideal_y
"""
    
    print("\n=== 生成されたPythonコード ===")
    print(code)
    
    return code

if __name__ == "__main__":
    try:
        X = solve_transformation()
        generate_python_code(X)
    except ImportError:
        print("NumPy が必要です。pip install numpy でインストールしてください")
        print("または、手動で線形回帰を計算する必要があります")