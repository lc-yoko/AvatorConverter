#!/usr/bin/env python3
"""
Spine エキスポータ - アバターデータをSpine形式でエキスポート
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import shutil

from mot_parser import MotParser, SwfMotionData, SwfAnimMatrix
from plist_parser import PlistParser, PlistData
from image_extractor import ImageExtractor


class SpineExporter:
    """Spine形式エキスポータ"""
    
    def __init__(self):
        self.project_name = "avatar"
        
    def export_avatar_to_spine(self, avatar_dir: str, output_dir: str, project_name: str = "avatar") -> bool:
        """
        アバターディレクトリ全体をSpine形式でエキスポート
        
        Args:
            avatar_dir: アバターディレクトリのパス
            output_dir: 出力ディレクトリ
            project_name: プロジェクト名
            
        Returns:
            bool: エキスポート成功時True
        """
        self.project_name = project_name
        avatar_path = Path(avatar_dir)
        output_path = Path(output_dir)
        
        if not avatar_path.exists():
            print(f"アバターディレクトリが見つかりません: {avatar_dir}")
            return False
        
        # 出力ディレクトリ作成
        output_path.mkdir(parents=True, exist_ok=True)
        
        try:
            # 1. パーツ分PNG画像を抽出
            print("ステップ 1: パーツ画像を抽出中...")
            sprite_files = self._extract_sprite_images(avatar_dir, output_path)
            if not sprite_files:
                print("スプライト抽出に失敗しました")
                return False
            
            # 2. プロジェクト用JSONファイルを作成
            print("ステップ 2: プロジェクトファイルを作成中...")
            project_data = self._create_project_json(avatar_dir, sprite_files)
            if not project_data:
                print("プロジェクトデータ作成に失敗しました")
                return False
            
            # プロジェクトファイル保存
            project_file = output_path / f"{project_name}.json"
            with open(project_file, 'w', encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)
            print(f"プロジェクトファイル作成: {project_file}")
            
            # 3. 各アニメーション用テキストファイルを作成
            print("ステップ 3: アニメーションファイルを作成中...")
            animation_files = self._create_animation_files(avatar_dir, output_path, project_data)
            
            print(f"エキスポート完了!")
            print(f"  出力先: {output_dir}")
            print(f"  プロジェクトファイル: {project_name}.json")
            print(f"  スプライト画像: {len(sprite_files)} 個")
            print(f"  アニメーションファイル: {len(animation_files)} 個")
            
            return True
            
        except Exception as e:
            print(f"エキスポートエラー: {e}")
            return False
    
    def _extract_sprite_images(self, avatar_dir: str, output_path: Path) -> Dict[str, str]:
        """スプライト画像を抽出"""
        try:
            extractor = ImageExtractor()
            
            # 画像出力用サブディレクトリ
            images_dir = output_path / "images"
            
            # スプライト抽出
            sprite_files = extractor.extract_avatar_sprites(avatar_dir, str(images_dir))
            
            # パスを相対パスに変換
            relative_sprites = {}
            for sprite_name, file_path in sprite_files.items():
                relative_path = Path(file_path).relative_to(output_path)
                relative_sprites[sprite_name] = str(relative_path).replace('\\\\', '/')
            
            return relative_sprites
            
        except Exception as e:
            print(f"スプライト抽出エラー: {e}")
            return {}
    
    def _create_project_json(self, avatar_dir: str, sprite_files: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """プロジェクト用JSONを作成"""
        try:
            # plistファイル読み込み
            avatar_path = Path(avatar_dir)
            img_dir = avatar_path / "img"
            plist_files = list(img_dir.glob("*.plist"))
            
            if not plist_files:
                print("plistファイルが見つかりません")
                return None
            
            plist_data = PlistParser.parse_plist_file(str(plist_files[0]))
            if not plist_data:
                print("plistファイル解析失敗")
                return None
            
            # サンプルモーションを読み込み（ステージサイズ取得用）
            mot_files = list(avatar_path.glob("*.mot"))
            stage_width, stage_height = 300, 300  # デフォルト
            
            if mot_files:
                motion_data = MotParser.parse_mot_file(str(mot_files[0]))
                if motion_data:
                    stage_width = motion_data.stage_width
                    stage_height = motion_data.stage_height
            
            # Spineプロジェクトデータ構造
            project_data = {
                "skeleton": {
                    "hash": f"{self.project_name}_generated",
                    "spine": "4.0.00",
                    "x": -stage_width // 2,
                    "y": -stage_height // 2,
                    "width": stage_width,
                    "height": stage_height,
                    "images": "./images/",
                    "audio": ""
                },
                "bones": [
                    {
                        "name": "root"
                    }
                ],
                "slots": [],
                "skins": [
                    {
                        "name": "default",
                        "attachments": {}
                    }
                ],
                "animations": {}
            }
            
            # スロットとアタッチメント作成
            default_skin = project_data["skins"][0]["attachments"]
            
            for sprite_name, sprite_file in sprite_files.items():
                # スプライト名からボーン名を生成
                bone_name = sprite_name.replace('.png', '').replace('_', '')
                
                # ボーンとスロット追加
                project_data["bones"].append({
                    "name": bone_name,
                    "parent": "root"
                })
                
                project_data["slots"].append({
                    "name": bone_name,
                    "bone": bone_name,
                    "attachment": bone_name
                })
                
                # アタッチメント追加
                if plist_data and sprite_name in plist_data.frames:
                    sprite_frame = plist_data.frames[sprite_name]
                    
                    default_skin[bone_name] = {
                        bone_name: {
                            "type": "region",
                            "name": bone_name,
                            "path": sprite_file,
                            "x": sprite_frame.offset_x,
                            "y": -sprite_frame.offset_y,  # Spineは上向きY軸
                            "width": sprite_frame.source_w,
                            "height": sprite_frame.source_h
                        }
                    }
                else:
                    # plistにない場合のフォールバック
                    default_skin[bone_name] = {
                        bone_name: {
                            "name": bone_name,
                            "path": sprite_file
                        }
                    }
            
            return project_data
            
        except Exception as e:
            print(f"プロジェクトJSON作成エラー: {e}")
            return None
    
    def _create_animation_files(self, avatar_dir: str, output_path: Path, project_data: Dict[str, Any]) -> List[str]:
        """アニメーション用テキストファイルを作成"""
        created_files = []
        
        try:
            avatar_path = Path(avatar_dir)
            mot_files = list(avatar_path.glob("*.mot"))
            
            for mot_file in mot_files:
                animation_name = mot_file.stem
                
                # モーションデータ読み込み
                motion_data = MotParser.parse_mot_file(str(mot_file))
                if not motion_data:
                    print(f"モーション読み込み失敗: {animation_name}")
                    continue
                
                # アニメーションデータ作成
                animation_data = self._create_single_animation(motion_data, project_data)
                
                # テキストファイルとして保存
                animation_file = output_path / f"{animation_name}.txt"
                with open(animation_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {animation_name} Animation Data\n")
                    f.write(f"# Total Frames: {motion_data.total_frame}\n")
                    f.write(f"# FPS: {1.0/motion_data.par_sec:.1f}\n")
                    f.write(f"# Duration: {motion_data.total_frame * motion_data.par_sec:.2f}s\n\n")
                    
                    # JSON形式でアニメーションデータを記述
                    json.dump(animation_data, f, indent=2, ensure_ascii=False)
                
                created_files.append(str(animation_file))
                print(f"アニメーションファイル作成: {animation_file.name}")
            
        except Exception as e:
            print(f"アニメーションファイル作成エラー: {e}")
        
        return created_files
    
    def _create_single_animation(self, motion_data: SwfMotionData, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """単一アニメーションのデータを作成"""
        animation_data = {
            "bones": {},
            "slots": {}
        }
        
        # ボーン名とスロット名のマッピング
        bone_mapping = {}
        for bone in project_data["bones"]:
            if bone["name"] != "root":
                bone_mapping[bone["name"]] = bone["name"]
        
        # フレームデータからタイムラインを生成
        frame_time = motion_data.par_sec
        
        for frame_idx, frame_layers in enumerate(motion_data.frames):
            time = frame_idx * frame_time
            
            for matrix in frame_layers:
                # スプライト名からボーン名に変換
                sprite_name = matrix.mc_name
                bone_name = sprite_name.replace('_', '') if sprite_name else ""
                
                if bone_name not in bone_mapping:
                    continue
                
                # ボーンアニメーション作成
                if bone_name not in animation_data["bones"]:
                    animation_data["bones"][bone_name] = {
                        "translate": [],
                        "scale": [],
                        "rotate": []
                    }
                
                # 変換行列から値を計算
                translate_x = matrix.tx - motion_data.stage_width // 2
                translate_y = -(matrix.ty - motion_data.stage_height // 2)  # Y軸反転
                
                # スケール計算
                scale_x = (matrix.a * matrix.a + matrix.c * matrix.c) ** 0.5
                scale_y = (matrix.b * matrix.b + matrix.d * matrix.d) ** 0.5
                
                # 回転計算（ラジアンから度へ）
                rotation = math.atan2(matrix.b, matrix.a) * 180 / math.pi
                
                # キーフレーム追加
                animation_data["bones"][bone_name]["translate"].append({
                    "time": time,
                    "x": round(translate_x, 2),
                    "y": round(translate_y, 2)
                })
                
                animation_data["bones"][bone_name]["scale"].append({
                    "time": time,
                    "x": round(scale_x, 3),
                    "y": round(scale_y, 3)
                })
                
                animation_data["bones"][bone_name]["rotate"].append({
                    "time": time,
                    "angle": round(rotation, 2)
                })
                
                # カラー変換があればスロットアニメーションも追加
                if any(c != 1.0 for c in matrix.color_transform[::2]) or any(c != 0.0 for c in matrix.color_transform[1::2]):
                    if bone_name not in animation_data["slots"]:
                        animation_data["slots"][bone_name] = {
                            "color": []
                        }
                    
                    # RGBA値計算
                    r = int((matrix.color_transform[0] * 255 + matrix.color_transform[1]) * 255) & 0xFF
                    g = int((matrix.color_transform[2] * 255 + matrix.color_transform[3]) * 255) & 0xFF
                    b = int((matrix.color_transform[4] * 255 + matrix.color_transform[5]) * 255) & 0xFF
                    a = int((matrix.color_transform[6] * 255 + matrix.color_transform[7]) * 255) & 0xFF
                    
                    color_hex = f"{r:02x}{g:02x}{b:02x}{a:02x}"
                    
                    animation_data["slots"][bone_name]["color"].append({
                        "time": time,
                        "color": color_hex
                    })
        
        return animation_data


# mathモジュールのインポートを追加
import math


def main():
    """コマンドライン実行"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Spine エキスポートツール")
    parser.add_argument("avatar_dir", help="アバターディレクトリのパス")
    parser.add_argument("-o", "--output", required=True, help="出力ディレクトリ")
    parser.add_argument("-n", "--name", default="avatar", help="プロジェクト名")
    
    args = parser.parse_args()
    
    exporter = SpineExporter()
    success = exporter.export_avatar_to_spine(args.avatar_dir, args.output, args.name)
    
    if not success:
        exit(1)


if __name__ == "__main__":
    # テスト実行
    exporter = SpineExporter()
    test_dir = "data/avatar/ava000_1"
    output_dir = "output/spine_export"
    
    if Path(test_dir).exists():
        success = exporter.export_avatar_to_spine(test_dir, output_dir, "ava000_1")
        if success:
            print("\nテスト完了!")
        else:
            print("\nテスト失敗")
    else:
        print(f"テストディレクトリが見つかりません: {test_dir}")