#!/usr/bin/env python3
"""
Cocos2D-X plist回転スプライトの正しい切り出し処理
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import os
from pathlib import Path
from typing import Dict, Optional, List
from plist_parser import PlistParser, PlistData, SpriteFrame


class FixedImageExtractor:
    """修正された画像抽出クラス"""
    
    def __init__(self):
        if not PIL_AVAILABLE:
            raise ImportError("Pillow library is required for image extraction")
    
    def _extract_single_sprite_fixed(self, atlas_image: Image.Image, sprite_frame: SpriteFrame) -> Optional[Image.Image]:
        """
        修正された単一スプライト抽出処理
        
        Cocos2D-X plistの回転スプライト仕様：
        - rotated: true の場合、アトラス上では時計回りに90度回転して配置
        - frame: アトラス上での実際の矩形（回転状態）
        - sourceColorRect: 元の画像での有効領域（非回転状態での座標）
        - sourceSize: 元の画像サイズ（非回転状態）
        """
        try:
            print(f"\n--- {sprite_frame.name} ---")
            print(f"rotated: {sprite_frame.rotated}")
            print(f"frame: ({sprite_frame.frame_x}, {sprite_frame.frame_y}) {sprite_frame.frame_w}x{sprite_frame.frame_h}")
            print(f"sourceSize: {sprite_frame.source_w}x{sprite_frame.source_h}")
            print(f"sourceColorRect: ({sprite_frame.source_rect_x}, {sprite_frame.source_rect_y}) {sprite_frame.source_rect_w}x{sprite_frame.source_rect_h}")
            print(f"offset: ({sprite_frame.offset_x}, {sprite_frame.offset_y})")
            
            # Step 1: アトラスから切り出し
            frame_rect = (
                sprite_frame.frame_x,
                sprite_frame.frame_y,
                sprite_frame.frame_x + sprite_frame.frame_w,
                sprite_frame.frame_y + sprite_frame.frame_h
            )
            
            if (frame_rect[0] < 0 or frame_rect[1] < 0 or 
                frame_rect[2] > atlas_image.width or frame_rect[3] > atlas_image.height):
                print(f"    エラー: フレーム範囲が画像外: {frame_rect}")
                return None
            
            cropped_image = atlas_image.crop(frame_rect)
            print(f"切り出し後サイズ: {cropped_image.size}")
            
            # Step 2: 回転処理
            if sprite_frame.rotated:
                # Cocos2D-X では rotated: true = 時計回りに90度回転されてアトラスに配置
                # 元に戻すには反時計回りに90度回転
                cropped_image = cropped_image.transpose(Image.Transpose.ROTATE_90)
                print(f"回転後サイズ: {cropped_image.size}")
            
            # Step 3: ソースサイズのキャンバスに配置
            # Cocos2D-X の仕様：
            # - sourceColorRect のサイズは回転後の画像サイズと一致すべき
            # - rotated=true の場合、sourceColorRect は回転前座標系での位置だが、
            #   実際のサイズは回転後の画像サイズと合致する
            
            if (sprite_frame.source_w > 0 and sprite_frame.source_h > 0):
                # 新しいキャンバスを作成（透明背景）
                final_image = Image.new('RGBA', (sprite_frame.source_w, sprite_frame.source_h), (0, 0, 0, 0))
                
                # 配置位置を計算
                paste_x = sprite_frame.source_rect_x
                paste_y = sprite_frame.source_rect_y
                
                print(f"キャンバスサイズ: {sprite_frame.source_w}x{sprite_frame.source_h}")
                print(f"配置位置: ({paste_x}, {paste_y})")
                print(f"配置する画像サイズ: {cropped_image.size}")
                
                # 回転された画像の場合、サイズが期待と異なる場合がある
                # この場合は sourceColorRect のサイズを信頼する
                expected_w = sprite_frame.source_rect_w
                expected_h = sprite_frame.source_rect_h
                print(f"期待サイズ: {expected_w}x{expected_h}")
                
                # サイズが合わない場合はリサイズ
                if cropped_image.size != (expected_w, expected_h):
                    print(f"    サイズ調整: {cropped_image.size} -> ({expected_w}, {expected_h})")
                    cropped_image = cropped_image.resize((expected_w, expected_h), Image.LANCZOS)
                
                # 配置可能かチェック
                if (paste_x + expected_w <= sprite_frame.source_w and 
                    paste_y + expected_h <= sprite_frame.source_h and
                    paste_x >= 0 and paste_y >= 0):
                    final_image.paste(cropped_image, (paste_x, paste_y))
                    return final_image
                else:
                    print(f"    警告: 配置範囲外 - そのまま返す")
                    return cropped_image
            else:
                # ソースサイズ情報がない場合
                return cropped_image
                
        except Exception as e:
            print(f"    スプライト抽出エラー: {e}")
            return None
    
    def test_extraction(self, avatar_dir: str, output_dir: str) -> Dict[str, str]:
        """テスト用抽出"""
        avatar_path = Path(avatar_dir)
        img_dir = avatar_path / "img"
        
        plist_files = list(img_dir.glob("*.plist"))
        png_files = list(img_dir.glob("*.png"))
        
        if not plist_files or not png_files:
            return {}
        
        plist_data = PlistParser.parse_plist_file(str(plist_files[0]))
        if not plist_data:
            return {}
        
        try:
            atlas_image = Image.open(str(png_files[0]))
        except Exception as e:
            print(f"アトラス読み込みエラー: {e}")
            return {}
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        extracted_files = {}
        
        # 問題のスプライトを重点的にテスト
        test_sprites = ["ava000_1_ar_right.png", "ava000_1_ar_right_hand.png", "ava000_1_ar_left.png"]
        
        for sprite_name in test_sprites:
            if sprite_name not in plist_data.frames:
                continue
                
            sprite_frame = plist_data.frames[sprite_name]
            
            sprite_image = self._extract_single_sprite_fixed(atlas_image, sprite_frame)
            
            if sprite_image:
                base_name = sprite_name.replace('.png', '') + '_FIXED.png'
                output_file = output_path / base_name
                
                sprite_image.save(str(output_file), 'PNG')
                extracted_files[sprite_name] = str(output_file)
                print(f"OK 抽出完了: {base_name}")
            else:
                print(f"NG 抽出失敗: {sprite_name}")
        
        return extracted_files


def main():
    """テスト実行"""
    if not PIL_AVAILABLE:
        print("Pillow ライブラリが必要です")
        return
    
    extractor = FixedImageExtractor()
    test_dir = "data/avatar/ava000_1"
    output_dir = "output/fixed_extraction"
    
    if Path(test_dir).exists():
        result = extractor.test_extraction(test_dir, output_dir)
        print(f"\n修正版テスト完了: {len(result)} 個のスプライトをテスト")
    else:
        print(f"テストディレクトリが見つかりません: {test_dir}")


if __name__ == "__main__":
    main()