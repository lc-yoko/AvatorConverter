#!/usr/bin/env python3
"""
plist分解による座標情報損失の検証

元のplistデータと分解後の個別画像での座標計算を比較
"""

from animation_player import AnimationRenderer, PlistParser
from pathlib import Path
from PIL import Image

def compare_plist_vs_extracted():
    """plist方式と抽出済み方式を比較"""
    
    print("=== plist座標情報損失検証 ===")
    
    # 1. 元のplist+png方式で読み込み
    print("\n[1] 元plist+png方式:")
    renderer_plist = AnimationRenderer()
    success_plist = renderer_plist.load_sprite_data('data/avatar/ava001_1')
    
    if success_plist:
        print(f"  読み込み成功: {len(renderer_plist.sprites)} 個のスプライト")
        print(f"  plistデータ: {len(renderer_plist.plist_data.frames) if renderer_plist.plist_data else 0} フレーム")
    else:
        print("  読み込み失敗")
    
    # 2. 抽出済みpng方式で読み込み
    print("\n[2] 抽出済みpng方式:")
    renderer_extracted = AnimationRenderer()
    success_extracted = renderer_extracted.load_sprite_data('extracted_sprites/ava001_1')
    
    if success_extracted:
        print(f"  読み込み成功: {len(renderer_extracted.sprites)} 個のスプライト")
    else:
        print("  読み込み失敗")
    
    # 3. 共通スプライトの比較
    if success_plist and success_extracted:
        print("\n[3] スプライト比較:")
        
        common_sprites = set(renderer_plist.sprites.keys()) & set(renderer_extracted.sprites.keys())
        print(f"  共通スプライト: {len(common_sprites)} 個")
        
        for sprite_name in sorted(list(common_sprites)[:5]):  # 最初の5個
            img_plist = renderer_plist.sprites[sprite_name]
            img_extracted = renderer_extracted.sprites[sprite_name]
            
            print(f"\n  {sprite_name}:")
            print(f"    plist版サイズ: {img_plist.size}")
            print(f"    抽出版サイズ: {img_extracted.size}")
            print(f"    サイズ一致: {img_plist.size == img_extracted.size}")
            
            # ピクセルデータ比較（簡易）
            if img_plist.size == img_extracted.size:
                # 小さい画像なら完全比較
                if img_plist.size[0] * img_plist.size[1] < 10000:
                    try:
                        pixels_match = list(img_plist.getdata()) == list(img_extracted.getdata())
                        print(f"    ピクセル一致: {pixels_match}")
                    except:
                        print(f"    ピクセル比較: エラー")
                else:
                    print(f"    ピクセル比較: スキップ（大きすぎる）")
    
    return renderer_plist, renderer_extracted

def analyze_plist_frame_data():
    """plistのフレームデータを詳細分析"""
    
    print("\n=== plistフレームデータ詳細 ===")
    
    plist_path = "data/avatar/ava001_1/img/ava001_1.plist"
    if not Path(plist_path).exists():
        print("plistファイルが見つかりません")
        return
    
    plist_data = PlistParser.parse_plist_file(plist_path)
    if not plist_data:
        print("plist解析失敗")
        return
    
    print(f"フレーム数: {len(plist_data.frames)}")
    print(f"画像サイズ: {plist_data.texture_width}x{plist_data.texture_height}")
    
    # 重要な座標情報を確認
    for sprite_name, frame in list(plist_data.frames.items())[:3]:
        print(f"\n{sprite_name}:")
        print(f"  位置: x={frame.x}, y={frame.y}")
        print(f"  サイズ: w={frame.w}, h={frame.h}")
        print(f"  オフセット: offsetX={frame.offset_x}, offsetY={frame.offset_y}")
        print(f"  元サイズ: sourceW={frame.source_w}, sourceH={frame.source_h}")
        print(f"  回転: rotated={frame.rotated}")
        
        # これらの情報が抽出過程で失われている可能性

def test_coordinate_calculation_difference():
    """座標計算の違いをテスト"""
    
    print("\n=== 座標計算差異テスト ===")
    
    # 元のplist方式と抽出方式で同じモーションデータを読み込み
    renderer_plist, renderer_extracted = compare_plist_vs_extracted()
    
    if not (renderer_plist and renderer_extracted):
        print("比較用データが準備できませんでした")
        return
    
    # モーションデータ読み込み
    mot_file = "data/avatar/ava001_1/idle_ava001_1.mot"
    renderer_plist.load_motion_data(mot_file)
    renderer_extracted.load_motion_data(mot_file)
    
    if not renderer_plist.motion_data:
        print("モーションデータ読み込み失敗")
        return
    
    frame_layers = renderer_plist.motion_data.frames[0]
    
    print(f"\n最初のフレーム: {len(frame_layers)} レイヤー")
    
    # ar_right_handで詳細比較
    for matrix in frame_layers:
        if matrix.mc_name == 'ar_right_hand':
            print(f"\n{matrix.mc_name} 座標計算比較:")
            print(f"  matrix: tx={matrix.tx}, ty={matrix.ty}")
            print(f"  transform: a={matrix.a:.3f}, b={matrix.b:.3f}, c={matrix.c:.3f}, d={matrix.d:.3f}")
            
            # 使用されるスプライト名
            sprite_name_plist = f"ava001_1_{matrix.mc_name}"
            sprite_name_extracted = sprite_name_plist
            
            if sprite_name_plist in renderer_plist.sprites:
                img_plist = renderer_plist.sprites[sprite_name_plist]
                print(f"  plist版スプライトサイズ: {img_plist.size}")
            
            if sprite_name_extracted in renderer_extracted.sprites:
                img_extracted = renderer_extracted.sprites[sprite_name_extracted]
                print(f"  抽出版スプライトサイズ: {img_extracted.size}")
            
            break

if __name__ == "__main__":
    compare_plist_vs_extracted()
    analyze_plist_frame_data()
    test_coordinate_calculation_difference()