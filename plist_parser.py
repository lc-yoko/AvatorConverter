#!/usr/bin/env python3
"""
Cocos2D-X plistファイルのパーサーと画像分解ツール
"""

import xml.etree.ElementTree as ET
import re
from typing import Dict, Tuple, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class SpriteFrame:
    """スプライトフレーム情報"""
    name: str
    # テクスチャアトラス上の位置とサイズ
    frame_x: int
    frame_y: int
    frame_w: int
    frame_h: int
    # オフセット
    offset_x: int
    offset_y: int
    # 回転情報
    rotated: bool
    # ソース画像情報
    source_rect_x: int
    source_rect_y: int
    source_rect_w: int
    source_rect_h: int
    source_w: int
    source_h: int
    
    def __post_init__(self):
        """データの正規化"""
        # 負の幅・高さは0に修正
        self.frame_w = max(0, self.frame_w)
        self.frame_h = max(0, self.frame_h)
        self.source_rect_w = max(0, self.source_rect_w)
        self.source_rect_h = max(0, self.source_rect_h)
        self.source_w = max(0, self.source_w)
        self.source_h = max(0, self.source_h)


@dataclass
class PlistData:
    """plistファイル全体の情報"""
    frames: Dict[str, SpriteFrame]
    texture_file: Optional[str] = None
    format: int = 2  # Cocos2D-X format
    
    def __post_init__(self):
        if self.frames is None:
            self.frames = {}


class PlistParser:
    """plistファイルのパーサー"""
    
    @staticmethod
    def parse_coordinate_string(coord_str: str) -> Tuple[int, int]:
        """
        座標文字列をパース
        例: "{82,332}" -> (82, 332)
        """
        # 正規表現で数値を抽出
        match = re.search(r'\{(-?\d+),(-?\d+)\}', coord_str)
        if match:
            return int(match.group(1)), int(match.group(2))
        return 0, 0
    
    @staticmethod
    def parse_size_string(size_str: str) -> Tuple[int, int]:
        """
        サイズ文字列をパース
        例: "{{82,332},{42,56}}" -> ((82, 332), (42, 56))
        """
        # frame形式: {{x,y},{w,h}}
        match = re.search(r'\{\{(-?\d+),(-?\d+)\},\{(-?\d+),(-?\d+)\}\}', size_str)
        if match:
            x, y = int(match.group(1)), int(match.group(2))
            w, h = int(match.group(3)), int(match.group(4))
            return x, y, w, h
        
        # 単純なサイズ形式: {w,h}
        match = re.search(r'\{(-?\d+),(-?\d+)\}', size_str)
        if match:
            return 0, 0, int(match.group(1)), int(match.group(2))
        
        return 0, 0, 0, 0
    
    @classmethod
    def parse_plist_file(cls, plist_path: str) -> Optional[PlistData]:
        """
        plistファイルを解析
        
        Args:
            plist_path: plistファイルのパス
            
        Returns:
            PlistData: 解析結果、失敗時はNone
        """
        try:
            tree = ET.parse(plist_path)
            root = tree.getroot()
            
            # plist/dict/key=frames/dict を探索
            main_dict = root.find('dict')
            if main_dict is None:
                print("plist形式が不正です")
                return None
            
            frames_dict = None
            texture_file = None
            
            # XMLの子要素を順次解析
            elements = list(main_dict)
            i = 0
            while i < len(elements):
                elem = elements[i]
                if elem.tag == 'key' and elem.text:
                    # キーの次の要素が値
                    if i + 1 < len(elements):
                        next_elem = elements[i + 1]
                        if elem.text == 'frames' and next_elem.tag == 'dict':
                            frames_dict = next_elem
                        elif elem.text == 'textureFileName' and next_elem.tag == 'string':
                            texture_file = next_elem.text
                        i += 2  # キーと値をスキップ
                    else:
                        i += 1
                else:
                    i += 1
            
            if frames_dict is None:
                print("framesセクションが見つかりません")
                return None
            
            # フレーム情報を解析
            frames = {}
            frame_elements = list(frames_dict)
            i = 0
            while i < len(frame_elements):
                elem = frame_elements[i]
                if elem.tag == 'key' and elem.text:
                    frame_name = elem.text
                    # 次の要素がフレームのdict
                    if i + 1 < len(frame_elements):
                        frame_dict = frame_elements[i + 1]
                        if frame_dict.tag == 'dict':
                            # フレーム内の情報を解析
                            frame_info = cls._parse_frame_dict(frame_dict)
                            if frame_info:
                                frame_info['name'] = frame_name
                                sprite_frame = SpriteFrame(**frame_info)
                                frames[frame_name] = sprite_frame
                        i += 2  # キーと値をスキップ
                    else:
                        i += 1
                else:
                    i += 1
            
            print(f"plist解析完了: {len(frames)} フレーム")
            return PlistData(frames=frames, texture_file=texture_file)
            
        except Exception as e:
            print(f"plist解析エラー: {e}")
            return None
    
    @classmethod
    def _parse_frame_dict(cls, frame_dict) -> Optional[Dict[str, Any]]:
        """フレーム情報の辞書を解析"""
        try:
            frame_info = {
                'frame_x': 0, 'frame_y': 0, 'frame_w': 0, 'frame_h': 0,
                'offset_x': 0, 'offset_y': 0,
                'rotated': False,
                'source_rect_x': 0, 'source_rect_y': 0, 'source_rect_w': 0, 'source_rect_h': 0,
                'source_w': 0, 'source_h': 0
            }
            
            # フレーム辞書の子要素を順次解析
            elements = list(frame_dict)
            i = 0
            while i < len(elements):
                elem = elements[i]
                if elem.tag == 'key' and elem.text:
                    key_name = elem.text
                    
                    if i + 1 < len(elements):
                        value_elem = elements[i + 1]
                    else:
                        i += 1
                        continue
                
                    if key_name == 'frame':
                        # フレーム位置とサイズ: {{x,y},{w,h}}
                        x, y, w, h = cls.parse_size_string(value_elem.text)
                        frame_info['frame_x'] = x
                        frame_info['frame_y'] = y
                        frame_info['frame_w'] = w
                        frame_info['frame_h'] = h
                        
                    elif key_name == 'offset':
                        # オフセット: {x,y}
                        x, y = cls.parse_coordinate_string(value_elem.text)
                        frame_info['offset_x'] = x
                        frame_info['offset_y'] = y
                        
                    elif key_name == 'rotated':
                        # 回転フラグ
                        frame_info['rotated'] = (value_elem.tag == 'true')
                        
                    elif key_name == 'sourceColorRect':
                        # ソース矩形: {{x,y},{w,h}}
                        x, y, w, h = cls.parse_size_string(value_elem.text)
                        frame_info['source_rect_x'] = x
                        frame_info['source_rect_y'] = y
                        frame_info['source_rect_w'] = w
                        frame_info['source_rect_h'] = h
                        
                    elif key_name == 'sourceSize':
                        # ソースサイズ: {w,h}
                        _, _, w, h = cls.parse_size_string(value_elem.text)
                        frame_info['source_w'] = w
                        frame_info['source_h'] = h
                    
                    i += 2  # キーと値をスキップ
                else:
                    i += 1
            
            return frame_info
            
        except Exception as e:
            print(f"フレーム解析エラー: {e}")
            return None


if __name__ == "__main__":
    # テスト実行
    test_file = "data/avatar/ava000_1/img/ava000_1.plist"
    if Path(test_file).exists():
        print(f"テストファイル: {test_file}")
        result = PlistParser.parse_plist_file(test_file)
        if result:
            print("解析成功!")
            print(f"フレーム数: {len(result.frames)}")
            print(f"テクスチャファイル: {result.texture_file}")
            
            # 最初の5フレームを表示
            for i, (name, frame) in enumerate(result.frames.items()):
                if i >= 5:
                    break
                print(f"  {name}: frame=({frame.frame_x},{frame.frame_y},{frame.frame_w},{frame.frame_h})")
        else:
            print("解析失敗")
    else:
        print(f"テストファイルが見つかりません: {test_file}")