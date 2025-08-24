#!/usr/bin/env python3
"""
Cocos2D-Xアンカーポイント実装の詳細調査

SwfAnimNode.cppでの実際のアンカー使用方法を分析
"""

from animation_player import AnimationRenderer
import math

def investigate_cocos_anchor_usage():
    """Cocos2D-Xでのアンカーポイント使用方法を調査"""
    
    print("=== Cocos2D-Xアンカー使用調査 ===")
    
    print("SwfAnimNode.cpp:259での処理:")
    print("mc->setAnchorPoint(ccp(matrix->getX()/matrix->getW()*-1, 1-matrix->getY()/matrix->getH()*-1));")
    print("")
    
    print("重要なポイント:")
    print("1. setAnchorPoint()は0.0-1.0の正規化座標")
    print("2. Cocos2D-Xでは左下原点、(0,0)=左下、(1,1)=右上")  
    print("3. アンカーポイントは描画基準点を指定")
    print("4. アフィン変換はアンカー基準で実行される")
    print("")
    
    print("現在の実装との比較:")
    print("元コード: anchor_y = 1 - matrix.y / matrix.h * -1")
    print("修正版: anchor_y = matrix.y / matrix.h * -1")
    print("Cocos原版: 1 - matrix.y / matrix.h * -1")
    print("")
    print("→ 元のコードが正しかった可能性！")

def test_original_anchor_formula():
    """元のアンカー計算式をテスト"""
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print(f"\n=== 元アンカー計算式での結果予測 ===")
    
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
            
        print(f"\n--- {part_name} ---")
        
        # 現在（修正版）のアンカー計算
        current_anchor_y = matrix.y / matrix.h * -1
        
        # 元（Cocos準拠）のアンカー計算
        original_anchor_y = 1 - matrix.y / matrix.h * -1
        
        print(f"matrix.y={matrix.y}, matrix.h={matrix.h}")
        print(f"現在のanchor_y: {current_anchor_y:.3f}")
        print(f"元のanchor_y: {original_anchor_y:.3f}")
        
        # スプライトサイズ
        sprite_name = f"ava001_1_{part_name}"
        if sprite_name in renderer.sprites:
            sprite_size = renderer.sprites[sprite_name].size
            
            # オフセット比較
            current_offset_y = sprite_size[1] * (current_anchor_y - 0.5)
            original_offset_y = sprite_size[1] * (original_anchor_y - 0.5)
            
            print(f"現在のY offset: {current_offset_y:.1f}")
            print(f"元のY offset: {original_offset_y:.1f}")
            print(f"差異: {original_offset_y - current_offset_y:.1f}")

def analyze_anchor_coordinate_system():
    """アンカー座標系の分析"""
    
    print(f"\n=== アンカー座標系分析 ===")
    
    print("座標系の整理:")
    print("1. Cocos2D-X: 左下原点 (0,0)=左下, (1,1)=右上")
    print("2. Tkinter/PIL: 左上原点 (0,0)=左上, (1,1)=右下")
    print("")
    
    print("アンカーポイントの意味:")
    print("- (0.5, 0.5) = 中央")
    print("- (0.0, 0.0) = Cocosでは左下、Tkinterでは左上")  
    print("- (1.0, 1.0) = Cocosでは右上、Tkinterでは右下")
    print("")
    
    print("問題の可能性:")
    print("1. Y軸座標系変換でアンカーも変換が必要？")
    print("2. アンカーオフセットの適用方向が逆？")
    print("3. 回転時のアンカー基準点処理が不適切？")

if __name__ == "__main__":
    investigate_cocos_anchor_usage()
    test_original_anchor_formula()  
    analyze_anchor_coordinate_system()
    
    print(f"\n=== 検証結論 ===")
    print("元のアンカー計算式が正しかった可能性が高い")
    print("修正を戻して別の問題を探すべき")