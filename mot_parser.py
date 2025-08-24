#!/usr/bin/env python3
"""
.motファイル（SWFモーションデータ）のパーサー実装
CLAUDE.mdのアーキテクチャに基づく最小実行可能なコンバータ
"""

import zlib
import struct
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import os


@dataclass
class SwfAnimMatrix:
    """SwfAnimMatrixのPython実装"""
    mc_name: str = ""
    blend_mode: str = ""
    # 変換行列
    a: float = 1.0
    b: float = 0.0  
    c: float = 0.0
    d: float = 1.0
    tx: float = 0.0
    ty: float = 0.0
    # サイズと位置
    w: float = 0.0
    h: float = 0.0
    x: float = 0.0
    y: float = 0.0
    # カラー変換
    color_transform: List[float] = None
    
    def __post_init__(self):
        if self.color_transform is None:
            self.color_transform = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0]  # RGBA multiplier + offset
    
    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'mc_name': self.mc_name,
            'blend_mode': self.blend_mode,
            'matrix': {
                'a': self.a, 'b': self.b, 'c': self.c, 'd': self.d,
                'tx': self.tx, 'ty': self.ty
            },
            'bounds': {'x': self.x, 'y': self.y, 'w': self.w, 'h': self.h},
            'color_transform': self.color_transform
        }


@dataclass  
class SwfMotionData:
    """SwfMotionDataのPython実装"""
    stage_width: int = 0
    stage_height: int = 0
    par_sec: float = 0.0  # フレームレート（1/FPS）
    total_frame: int = 0
    frames: List[List[SwfAnimMatrix]] = None
    labels: List[str] = None
    label_ends: Dict[str, int] = None
    
    def __post_init__(self):
        if self.frames is None:
            self.frames = []
        if self.labels is None:
            self.labels = []
        if self.label_ends is None:
            self.label_ends = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'stage_width': self.stage_width,
            'stage_height': self.stage_height,
            'fps': 1.0 / self.par_sec if self.par_sec > 0 else 30.0,
            'total_frame': self.total_frame,
            'frames': [
                [matrix.to_dict() for matrix in frame] 
                for frame in self.frames
            ],
            'labels': self.labels,
            'label_ends': self.label_ends
        }


class ByteReader:
    """バイナリデータリーダー（ByteReader.hの実装）"""
    
    def __init__(self, data: bytes):
        self.buffer = data
        self.size = len(data)
        self.position = 0
    
    def read_byte(self) -> int:
        if self.position >= self.size:
            raise EOFError("Buffer overflow")
        value = self.buffer[self.position]
        self.position += 1
        return value
    
    def read_bool(self) -> bool:
        return self.read_byte() != 0
    
    def read_short(self) -> int:
        if self.position + 2 > self.size:
            raise EOFError("Buffer overflow")
        value = struct.unpack('<h', self.buffer[self.position:self.position + 2])[0]
        self.position += 2
        return value
    
    def read_int(self) -> int:
        if self.position + 4 > self.size:
            raise EOFError("Buffer overflow")
        value = struct.unpack('<i', self.buffer[self.position:self.position + 4])[0]
        self.position += 4
        return value
    
    def read_float(self) -> float:
        if self.position + 4 > self.size:
            raise EOFError("Buffer overflow")
        value = struct.unpack('<f', self.buffer[self.position:self.position + 4])[0]
        self.position += 4
        return value
    
    def read_string(self) -> str:
        """長さプレフィックス付き文字列を読み込み"""
        length = self.read_short()
        if length < 0:
            raise ValueError(f"Invalid string length: {length}")
        
        if self.position + length > self.size:
            raise EOFError("Buffer overflow reading string")
        
        result = self.buffer[self.position:self.position + length].decode('utf-8', errors='replace')
        self.position += length
        return result


class MotParser:
    """
    .motファイルのパーサー
    SwfAnimNode::preloadの実装に基づく
    """
    
    @staticmethod
    def parse_mot_file(file_path: str) -> Optional[SwfMotionData]:
        """
        .motファイルを解析してSwfMotionDataを返す
        
        Args:
            file_path: .motファイルのパス
            
        Returns:
            SwfMotionData: 解析結果、失敗時はNone
        """
        try:
            # ファイルを読み込み
            with open(file_path, 'rb') as f:
                compressed_data = f.read()
            
            # zlib展開
            decompressed_data = zlib.decompress(compressed_data)
            print(f"展開後サイズ: {len(decompressed_data)} bytes")
            
            # バイナリリーダー初期化
            reader = ByteReader(decompressed_data)
            
            # SwfMotionData作成
            motion_data = SwfMotionData()
            
            # ヘッダー情報読み込み
            motion_data.stage_width = reader.read_short()
            motion_data.stage_height = reader.read_short()
            motion_data.par_sec = 1.0 / reader.read_short()  # FPS -> 時間
            motion_data.total_frame = reader.read_short()
            
            print(f"ステージサイズ: {motion_data.stage_width}x{motion_data.stage_height}")
            print(f"FPS: {1.0/motion_data.par_sec:.1f}")
            print(f"総フレーム数: {motion_data.total_frame}")
            
            # フレームデータ読み込み
            for frame_idx in range(motion_data.total_frame):
                mode = reader.read_short()
                layer_count = reader.read_short()
                label = reader.read_string()
                
                motion_data.labels.append(label)
                
                frame_layers = []
                
                for layer_idx in range(layer_count):
                    # サイズ・位置情報（mode < 0の場合のみ）
                    width = height = x = y = 0.0
                    if mode < 0:
                        width = reader.read_float()
                        height = reader.read_float()
                        x = reader.read_float()
                        y = reader.read_float()
                    
                    # レイヤー情報
                    mc_name = reader.read_string()
                    blend_mode = reader.read_string()
                    
                    # 変換行列
                    matrix_a = reader.read_float()
                    matrix_b = reader.read_float()
                    matrix_c = reader.read_float()
                    matrix_d = reader.read_float()
                    matrix_tx = reader.read_float()
                    matrix_ty = reader.read_float()
                    
                    # カラー変換
                    red_mult = reader.read_float()
                    red_offset = reader.read_float()
                    green_mult = reader.read_float()
                    green_offset = reader.read_float()
                    blue_mult = reader.read_float()
                    blue_offset = reader.read_float()
                    alpha_mult = reader.read_float()
                    alpha_offset = reader.read_float()
                    
                    # SwfAnimMatrix作成
                    matrix = SwfAnimMatrix(
                        mc_name=mc_name,
                        blend_mode=blend_mode,
                        a=matrix_a, b=matrix_b, c=matrix_c, d=matrix_d,
                        tx=matrix_tx, ty=matrix_ty,
                        w=width, h=height, x=x, y=y,
                        color_transform=[red_mult, red_offset, green_mult, green_offset,
                                       blue_mult, blue_offset, alpha_mult, alpha_offset]
                    )
                    
                    frame_layers.append(matrix)
                
                motion_data.frames.append(frame_layers)
                
                if frame_idx < 5:  # 最初の5フレームをログ出力
                    print(f"フレーム {frame_idx}: mode={mode}, layers={layer_count}, label='{label}'")
            
            print(f"解析完了: {len(motion_data.frames)} フレーム")
            return motion_data
            
        except Exception as e:
            print(f"パース エラー: {e}")
            return None


if __name__ == "__main__":
    # テスト実行
    test_file = "data/avatar/ava000_1/idle_ava000_1.mot"
    if os.path.exists(test_file):
        print(f"テストファイル: {test_file}")
        result = MotParser.parse_mot_file(test_file)
        if result:
            print("解析成功!")
            # JSON形式で出力テスト
            output_data = result.to_dict()
            print(f"JSON変換テスト: {len(json.dumps(output_data))} 文字")
        else:
            print("解析失敗")
    else:
        print(f"テストファイルが見つかりません: {test_file}")