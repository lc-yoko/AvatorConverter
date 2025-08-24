#!/usr/bin/env python3
"""
元実装の座標系を数学的に分析

SwfAnimNodeの階層構造を考慮した正確な座標変換を求める
"""

def analyze_cocos2dx_coordinate_system():
    """Cocos2D-X座標系の詳細分析"""
    
    print("=== Cocos2D-X座標系分析 ===")
    
    # 元実装の設定
    stage_width = 300
    stage_height = 300
    
    print(f"SwfAnimNode:")
    print(f"  サイズ: {stage_width}x{stage_height}")
    print(f"  アンカー: (0.5, 0.5)")
    print(f"  HelloWorldScene配置: (320, 564)")
    print()
    
    print(f"mainNode:")
    print(f"  位置: (0, 0) ← SwfAnimNode内の左下角")
    print(f"  実際の画面位置: (320-150, 564-150) = (170, 414)")
    print()
    
    # アフィン変換での座標例
    from animation_player import AnimationRenderer
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("元実装での予想座標 vs 現在の計算:")
    
    for matrix in frame_layers[:3]:  # 最初の3つ
        # 元実装でのアフィン変換後の位置
        affine_x = matrix.tx
        affine_y = -matrix.ty + stage_height
        
        # 元実装でのmainNode基準の最終位置
        cocos_final_x = affine_x  # mainNodeは(0,0)なので変化なし
        cocos_final_y = affine_y
        
        # HelloWorldSceneでの絶対位置
        absolute_x = 320 - 150 + cocos_final_x  # SwfAnimNodeの左下 + mainNode相対位置
        absolute_y = 564 - 150 + cocos_final_y
        
        # 現在の計算
        canvas_center_x = 200
        canvas_center_y = 200
        current_x = canvas_center_x + (affine_x - stage_width // 2)
        current_y = canvas_center_y + (stage_height // 2 - affine_y)
        
        print(f"\n{matrix.mc_name}:")
        print(f"  アフィン変換: ({affine_x}, {affine_y})")
        print(f"  元実装最終: ({absolute_x}, {absolute_y})")
        print(f"  現在の計算: ({current_x}, {current_y})")
        print(f"  差: ({current_x - absolute_x:.1f}, {current_y - absolute_y:.1f})")

def propose_correct_transformation():
    """正確な座標変換式を提案"""
    
    print("\n=== 正確な座標変換式の提案 ===")
    
    # 元実装の構造を正確に再現する座標変換
    print("元実装準拠の座標変換:")
    print("1. SwfAnimNode: HelloWorldScene(320, 564), anchor(0.5, 0.5)")
    print("2. mainNode: SwfAnimNode内の(0, 0)")
    print("3. スプライト: mainNode + アフィン変換")
    print()
    
    # プレビュー用の座標変換（元実装の比率を保持）
    print("プレビュー用座標変換案:")
    print("# キャンバス400x400で元実装の比率を再現")
    print("# HelloWorldScene(320, 564) → Canvas中央(200, 200)")
    print("# SwfAnimNodeの左下 (170, 414) → Canvas座標で計算")
    print()
    print("pos_x = canvas_center_x + transform_x - (stage_width // 2)")
    print("pos_y = canvas_center_y - transform_y + (stage_height // 2)")
    print("# Y座標の符号を確認する必要あり")

if __name__ == "__main__":
    analyze_cocos2dx_coordinate_system()
    propose_correct_transformation()