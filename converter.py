#!/usr/bin/env python3
"""
AvatorConverter - 最小実行可能なコンバータエンジン
.motファイルを様々な形式に変換する
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from mot_parser import MotParser, SwfMotionData, SwfAnimMatrix


class OutputFormat:
    """出力形式の定義"""
    JSON = "json"
    CSV = "csv"
    SPINE = "spine"  # Spine Animation用JSON
    

class AvatorConverter:
    """メインコンバータクラス"""
    
    def __init__(self):
        self.supported_formats = [OutputFormat.JSON, OutputFormat.CSV, OutputFormat.SPINE]
    
    def convert_file(self, input_path: str, output_path: str, format_type: str) -> bool:
        """
        単一ファイルを変換
        
        Args:
            input_path: 入力.motファイルのパス
            output_path: 出力ファイルのパス
            format_type: 出力形式
            
        Returns:
            bool: 変換成功時True
        """
        if format_type not in self.supported_formats:
            print(f"サポートされていない形式: {format_type}")
            return False
        
        # .motファイル解析
        print(f"解析中: {input_path}")
        motion_data = MotParser.parse_mot_file(input_path)
        
        if not motion_data:
            print("解析失敗")
            return False
        
        # 形式別変換
        try:
            if format_type == OutputFormat.JSON:
                self._convert_to_json(motion_data, output_path)
            elif format_type == OutputFormat.CSV:
                self._convert_to_csv(motion_data, output_path)
            elif format_type == OutputFormat.SPINE:
                self._convert_to_spine(motion_data, output_path)
            
            print(f"変換完了: {output_path}")
            return True
            
        except Exception as e:
            print(f"変換エラー: {e}")
            return False
    
    def convert_avatar_directory(self, avatar_dir: str, output_dir: str, format_type: str) -> bool:
        """
        アバターディレクトリ全体を変換
        
        Args:
            avatar_dir: アバターディレクトリのパス（例：data/avatar/ava000_1）
            output_dir: 出力ディレクトリ
            format_type: 出力形式
            
        Returns:
            bool: 変換成功時True
        """
        avatar_path = Path(avatar_dir)
        if not avatar_path.exists():
            print(f"ディレクトリが見つかりません: {avatar_dir}")
            return False
        
        # 出力ディレクトリ作成
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # .motファイルを検索
        mot_files = list(avatar_path.glob("*.mot"))
        if not mot_files:
            print(f".motファイルが見つかりません: {avatar_dir}")
            return False
        
        success_count = 0
        for mot_file in mot_files:
            # 出力ファイル名を決定
            base_name = mot_file.stem
            if format_type == OutputFormat.JSON:
                output_file = output_path / f"{base_name}.json"
            elif format_type == OutputFormat.CSV:
                output_file = output_path / f"{base_name}.csv"
            elif format_type == OutputFormat.SPINE:
                output_file = output_path / f"{base_name}_spine.json"
            
            # 変換実行
            if self.convert_file(str(mot_file), str(output_file), format_type):
                success_count += 1
        
        print(f"変換完了: {success_count}/{len(mot_files)} ファイル")
        return success_count > 0
    
    def _convert_to_json(self, motion_data: SwfMotionData, output_path: str):
        """JSON形式で出力"""
        data = motion_data.to_dict()
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _convert_to_csv(self, motion_data: SwfMotionData, output_path: str):
        """CSV形式で出力（フレーム単位の変換行列）"""
        import csv
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # ヘッダー
            writer.writerow([
                'frame', 'layer', 'mc_name', 'blend_mode',
                'matrix_a', 'matrix_b', 'matrix_c', 'matrix_d', 'matrix_tx', 'matrix_ty',
                'pos_x', 'pos_y', 'width', 'height',
                'red_mult', 'red_offset', 'green_mult', 'green_offset',
                'blue_mult', 'blue_offset', 'alpha_mult', 'alpha_offset',
                'label'
            ])
            
            # データ
            for frame_idx, frame_layers in enumerate(motion_data.frames):
                label = motion_data.labels[frame_idx] if frame_idx < len(motion_data.labels) else ""
                
                for layer_idx, matrix in enumerate(frame_layers):
                    writer.writerow([
                        frame_idx, layer_idx, matrix.mc_name, matrix.blend_mode,
                        matrix.a, matrix.b, matrix.c, matrix.d, matrix.tx, matrix.ty,
                        matrix.x, matrix.y, matrix.w, matrix.h,
                        *matrix.color_transform,
                        label
                    ])
    
    def _convert_to_spine(self, motion_data: SwfMotionData, output_path: str):
        """Spine Animation形式で出力"""
        # 簡易的なSpine JSON構造
        spine_data = {
            "skeleton": {
                "hash": "generated",
                "spine": "4.0.00",
                "width": motion_data.stage_width,
                "height": motion_data.stage_height,
                "fps": 1.0 / motion_data.par_sec if motion_data.par_sec > 0 else 30.0
            },
            "bones": [
                {"name": "root"}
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
        
        # スロットとボーンを動的に生成
        bone_names = set()
        for frame in motion_data.frames:
            for matrix in frame:
                if matrix.mc_name and matrix.mc_name not in bone_names:
                    bone_names.add(matrix.mc_name)
                    spine_data["bones"].append({
                        "name": matrix.mc_name,
                        "parent": "root"
                    })
                    spine_data["slots"].append({
                        "name": matrix.mc_name,
                        "bone": matrix.mc_name
                    })
        
        # アニメーション生成
        if motion_data.frames:
            animation_name = "default"
            spine_data["animations"][animation_name] = {
                "bones": {}
            }
            
            # 各ボーンのタイムライン生成
            for bone_name in bone_names:
                bone_timeline = {
                    "translate": [],
                    "scale": [],
                    "rotate": []
                }
                
                for frame_idx, frame_layers in enumerate(motion_data.frames):
                    time = frame_idx * motion_data.par_sec
                    
                    for matrix in frame_layers:
                        if matrix.mc_name == bone_name:
                            bone_timeline["translate"].append({
                                "time": time,
                                "x": matrix.tx,
                                "y": matrix.ty
                            })
                            
                            # スケール計算（行列から）
                            scale_x = (matrix.a * matrix.a + matrix.c * matrix.c) ** 0.5
                            scale_y = (matrix.b * matrix.b + matrix.d * matrix.d) ** 0.5
                            
                            bone_timeline["scale"].append({
                                "time": time,
                                "x": scale_x,
                                "y": scale_y
                            })
                            break
                
                if bone_timeline["translate"]:  # データがある場合のみ追加
                    spine_data["animations"][animation_name]["bones"][bone_name] = bone_timeline
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(spine_data, f, indent=2, ensure_ascii=False)


def main():
    """コマンドライン実行"""
    parser = argparse.ArgumentParser(description="AvatorConverter - .motファイル変換ツール")
    parser.add_argument("input", help="入力ファイルまたはディレクトリ")
    parser.add_argument("-o", "--output", required=True, help="出力パス")
    parser.add_argument("-f", "--format", choices=["json", "csv", "spine"], 
                       default="json", help="出力形式")
    parser.add_argument("--batch", action="store_true", 
                       help="ディレクトリ内の全.motファイルを一括変換")
    
    args = parser.parse_args()
    
    converter = AvatorConverter()
    
    if args.batch:
        success = converter.convert_avatar_directory(args.input, args.output, args.format)
    else:
        success = converter.convert_file(args.input, args.output, args.format)
    
    if not success:
        exit(1)


if __name__ == "__main__":
    main()