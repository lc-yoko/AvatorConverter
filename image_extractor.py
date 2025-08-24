#!/usr/bin/env python3
"""
画像分解ツール - plistファイルに基づいてテクスチャアトラスから個別スプライトを抽出
"""

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("警告: Pillowライブラリが見つかりません")
    print("インストールコマンド: pip install Pillow")

import os
from pathlib import Path
from typing import Dict, Optional, List
from plist_parser import PlistParser, PlistData, SpriteFrame


class ImageExtractor:
    """画像抽出クラス"""
    
    def __init__(self):
        if not PIL_AVAILABLE:
            raise ImportError("Pillow library is required for image extraction")
    
    def extract_sprites_from_atlas(self, 
                                 atlas_image_path: str,
                                 plist_path: str,
                                 output_dir: str) -> Dict[str, str]:
        """
        テクスチャアトラスから個別スプライトを抽出
        
        Args:
            atlas_image_path: テクスチャアトラス画像のパス
            plist_path: plistファイルのパス
            output_dir: 出力ディレクトリ
            
        Returns:
            Dict[str, str]: {スプライト名: 出力ファイルパス}
        """
        # plistファイル解析
        plist_data = PlistParser.parse_plist_file(plist_path)
        if not plist_data:
            print(f"plistファイルの解析に失敗: {plist_path}")
            return {}
        
        # 画像読み込み
        try:
            atlas_image = Image.open(atlas_image_path)
        except Exception as e:
            print(f"テクスチャアトラス読み込みエラー: {e}")
            return {}
        
        # 出力ディレクトリ作成
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        extracted_files = {}
        
        print(f"スプライト抽出開始: {len(plist_data.frames)} 個")
        
        for sprite_name, sprite_frame in plist_data.frames.items():
            try:
                # スプライト画像を抽出
                sprite_image = self._extract_single_sprite(atlas_image, sprite_frame)
                
                if sprite_image:
                    # ファイル名を決定（.pngを除去して.pngを追加）
                    base_name = sprite_name.replace('.png', '') + '.png'
                    output_file = output_path / base_name
                    
                    # 画像保存
                    sprite_image.save(str(output_file), 'PNG')
                    extracted_files[sprite_name] = str(output_file)
                    print(f"  抽出完了: {base_name}")
                else:
                    print(f"  抽出失敗: {sprite_name}")
                    
            except Exception as e:
                print(f"  抽出エラー ({sprite_name}): {e}")
        
        print(f"抽出完了: {len(extracted_files)}/{len(plist_data.frames)} 個")
        return extracted_files
    
    def _extract_single_sprite(self, atlas_image: Image.Image, sprite_frame: SpriteFrame) -> Optional[Image.Image]:
        """
        単一スプライトを抽出
        
        Args:
            atlas_image: アトラス画像
            sprite_frame: スプライト情報
            
        Returns:
            Image.Image: 抽出されたスプライト画像、失敗時はNone
        """
        try:
            # v3参考コード方式: rotated=true の場合、切り出しサイズを入れ替え
            x, y, w, h = sprite_frame.frame_x, sprite_frame.frame_y, sprite_frame.frame_w, sprite_frame.frame_h
            is_rot = sprite_frame.rotated
            crop_w, crop_h = (h, w) if is_rot else (w, h)
            
            # フレーム矩形（v3方式）
            frame_rect = (x, y, x + crop_w, y + crop_h)
            
            # 範囲チェック
            if (frame_rect[0] < 0 or frame_rect[1] < 0 or 
                frame_rect[2] > atlas_image.width or frame_rect[3] > atlas_image.height):
                print(f"    警告: フレーム範囲が画像外: {frame_rect}")
                return None
            
            # 画像を切り出し
            cropped_image = atlas_image.crop(frame_rect)
            
            # v3参考コード方式: 回転処理（ROTATE_90を使用）
            if is_rot:
                try:
                    # 新しいPIL形式
                    cropped_image = cropped_image.transpose(Image.Transpose.ROTATE_90)
                except AttributeError:
                    # 古いPIL形式のフォールバック
                    cropped_image = cropped_image.transpose(Image.ROTATE_90)
            
            # v3参考コード方式: 切り出し・回転した画像をそのまま返す（sourceSize処理なし）
            return cropped_image
                
        except Exception as e:
            print(f"    スプライト抽出エラー: {e}")
            return None
    
    def extract_avatar_sprites(self, avatar_dir: str, output_dir: str) -> Dict[str, str]:
        """
        アバターディレクトリからスプライトを抽出
        
        Args:
            avatar_dir: アバターディレクトリのパス（例：data/avatar/ava000_1）
            output_dir: 出力ディレクトリ
            
        Returns:
            Dict[str, str]: {スプライト名: 出力ファイルパス}
        """
        avatar_path = Path(avatar_dir)
        if not avatar_path.exists():
            print(f"アバターディレクトリが見つかりません: {avatar_dir}")
            return {}
        
        # img ディレクトリを探す
        img_dir = avatar_path / "img"
        if not img_dir.exists():
            print(f"imgディレクトリが見つかりません: {img_dir}")
            return {}
        
        # plistとpngファイルを探す
        plist_files = list(img_dir.glob("*.plist"))
        png_files = list(img_dir.glob("*.png"))
        
        if not plist_files:
            print(f"plistファイルが見つかりません: {img_dir}")
            return {}
        
        if not png_files:
            print(f"pngファイルが見つかりません: {img_dir}")
            return {}
        
        # 最初のplistとpngのペアを使用
        plist_file = plist_files[0]
        png_file = png_files[0]
        
        print(f"使用ファイル:")
        print(f"  plist: {plist_file}")
        print(f"  png: {png_file}")
        
        return self.extract_sprites_from_atlas(str(png_file), str(plist_file), output_dir)


def main():
    """コマンドライン実行用"""
    if not PIL_AVAILABLE:
        print("Pillow ライブラリが必要です")
        print("インストールコマンド: pip install Pillow")
        return
    
    import argparse
    
    parser = argparse.ArgumentParser(description="スプライト抽出ツール")
    parser.add_argument("avatar_dir", help="アバターディレクトリのパス")
    parser.add_argument("-o", "--output", default="extracted_sprites", help="出力ディレクトリ")
    
    args = parser.parse_args()
    
    extractor = ImageExtractor()
    result = extractor.extract_avatar_sprites(args.avatar_dir, args.output)
    
    if result:
        print(f"\n抽出成功: {len(result)} 個のスプライト")
    else:
        print("抽出失敗")


if __name__ == "__main__":
    # テスト実行
    if PIL_AVAILABLE:
        extractor = ImageExtractor()
        test_dir = "data/avatar/ava000_1"
        output_dir = "output/extracted_sprites"
        
        if Path(test_dir).exists():
            result = extractor.extract_avatar_sprites(test_dir, output_dir)
            print(f"\nテスト完了: {len(result)} 個のスプライトを抽出")
        else:
            print(f"テストディレクトリが見つかりません: {test_dir}")
    else:
        print("テスト実行にはPillowライブラリが必要です")