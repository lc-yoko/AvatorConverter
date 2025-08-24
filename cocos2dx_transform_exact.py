#!/usr/bin/env python3
"""
Cocos2D-Xの setAdditionalTransform を正確に再現する実装

元実装: アフィン変換行列で位置・回転・スケールを一括処理
"""

import math
from PIL import Image, ImageTk
import numpy as np

def apply_cocos2dx_additional_transform(sprite_img, matrix, stage_width=300, stage_height=300):
    """
    Cocos2D-Xの setAdditionalTransform を正確に再現
    
    元実装:
    CCAffineTransform affineTransform = __CCAffineTransformMake(
        matrix->getA(),     -matrix->getB(),
        -matrix->getC(),    matrix->getD(),
        matrix->getTx(),
        -matrix->getTy()+swfMotionData->getStageHeight()
    );
    mc->setAdditionalTransform(affineTransform);
    """
    
    # アフィン変換行列（Cocos2D-X準拠）
    a, b = matrix.a, -matrix.b
    c, d = -matrix.c, matrix.d
    tx = matrix.tx
    ty = -matrix.ty + stage_height
    
    print(f"アフィン行列: [{a:.3f}, {b:.3f}, {tx:.1f}]")
    print(f"             [{c:.3f}, {d:.3f}, {ty:.1f}]")
    
    # 変換行列を3x3形式で表現
    transform_matrix = [
        a, b, tx,
        c, d, ty
    ]
    
    try:
        # PILのアフィン変換を使用（6パラメータ形式）
        # PILの座標系: (0,0)が左上
        # Cocos2D-X: (0,0)が左下
        
        # Y軸反転を考慮したアフィン変換
        transformed_img = sprite_img.transform(
            sprite_img.size,
            Image.AFFINE,
            transform_matrix,
            resample=Image.BICUBIC
        )
        
        return transformed_img, (0, 0)  # 位置はアフィン変換に含まれる
        
    except Exception as e:
        print(f"アフィン変換エラー: {e}")
        return sprite_img, (tx, ty)  # フォールバック

def test_exact_transform():
    """正確なアフィン変換のテスト"""
    
    from animation_player import AnimationRenderer
    
    renderer = AnimationRenderer()
    renderer.load_sprite_data('extracted_sprites/ava001_1')
    renderer.load_motion_data('data/avatar/ava001_1/idle_ava001_1.mot')
    
    frame_layers = renderer.motion_data.frames[0]
    
    print("=== Cocos2D-X正確変換テスト ===")
    
    for matrix in frame_layers:
        if matrix.mc_name == 'ar_right_hand':
            print(f"\n{matrix.mc_name}:")
            print(f"  元の値: a={matrix.a:.3f}, b={matrix.b:.3f}")
            print(f"          c={matrix.c:.3f}, d={matrix.d:.3f}")
            print(f"          tx={matrix.tx}, ty={matrix.ty}")
            
            sprite_name = f"ava001_1_{matrix.mc_name}"
            if sprite_name in renderer.sprites:
                sprite_img = renderer.sprites[sprite_name]
                transformed_img, pos = apply_cocos2dx_additional_transform(
                    sprite_img, matrix, 
                    renderer.motion_data.stage_width, 
                    renderer.motion_data.stage_height
                )
                print(f"  変換完了: サイズ{transformed_img.size}, 位置{pos}")
            
            break

if __name__ == "__main__":
    test_exact_transform()