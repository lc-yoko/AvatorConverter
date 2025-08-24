#!/usr/bin/env python3
"""
アニメーションプレイヤー - .motファイルと画像データを再生するGUIツール
Spine エキスポート機能付き
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import json
from typing import Dict, List, Optional, Tuple
import math

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from mot_parser import MotParser, SwfMotionData, SwfAnimMatrix
from plist_parser import PlistParser, PlistData
from image_extractor import ImageExtractor
from spine_exporter import SpineExporter


class AnimationRenderer:
    """アニメーションレンダラー"""
    
    def __init__(self, canvas_width: int = 400, canvas_height: int = 400):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        self.sprites = {}  # {sprite_name: PIL.Image}
        self.plist_data: Optional[PlistData] = None
        self.motion_data: Optional[SwfMotionData] = None
        self.part_visibility_filter = None  # 外部からの表示制御フィルタ
        
    def load_sprite_data(self, avatar_dir: str) -> bool:
        """スプライトデータを読み込み"""
        avatar_path = Path(avatar_dir)
        
        # 抽出済みスプライトディレクトリの場合
        if avatar_path.name.startswith('ava') and not (avatar_path / "img").exists():
            return self._load_extracted_sprites(avatar_dir)
        
        # 通常のアバターディレクトリの場合
        img_dir = avatar_path / "img"
        
        if not img_dir.exists():
            return False
        
        # plistとpngファイルを読み込み
        plist_files = list(img_dir.glob("*.plist"))
        png_files = list(img_dir.glob("*.png"))
        
        if not plist_files or not png_files:
            return False
        
        # plistデータ読み込み
        self.plist_data = PlistParser.parse_plist_file(str(plist_files[0]))
        if not self.plist_data:
            return False
        
        # テクスチャアトラス読み込み
        if PIL_AVAILABLE:
            try:
                atlas_image = Image.open(str(png_files[0]))
                
                # 各スプライトを切り出し
                extractor = ImageExtractor()
                for sprite_name, sprite_frame in self.plist_data.frames.items():
                    sprite_img = extractor._extract_single_sprite(atlas_image, sprite_frame)
                    if sprite_img:
                        # スプライト名からファイル名部分を抽出
                        clean_name = sprite_name.replace('.png', '')
                        self.sprites[clean_name] = sprite_img
                
                # efスプライト（エフェクト）を読み込み
                self._load_ef_sprites()
                
                print(f"スプライト読み込み完了: {len(self.sprites)} 個")
                return True
                
            except Exception as e:
                print(f"スプライト読み込みエラー: {e}")
                return False
    
    def _load_extracted_sprites(self, sprite_dir: str) -> bool:
        """抽出済みスプライトファイルを読み込み"""
        if not PIL_AVAILABLE:
            print("PIL not available for extracted sprites")
            return False
        
        sprite_path = Path(sprite_dir)
        if not sprite_path.exists():
            print(f"Sprite directory not found: {sprite_dir}")
            return False
        
        try:
            self.sprites = {}
            png_files = list(sprite_path.glob("*.png"))
            
            for png_file in png_files:
                sprite_name = png_file.stem  # ファイル名から.pngを除去
                sprite_img = Image.open(str(png_file))
                self.sprites[sprite_name] = sprite_img
            
            print(f"抽出済みスプライト読み込み完了: {len(self.sprites)} 個")
            print(f"読み込まれたスプライト: {list(self.sprites.keys())[:5]}...")
            
            # 元のplistからoffset情報を読み込み
            self._load_plist_offset_info(sprite_dir)
            
            # efスプライト（エフェクト）を読み込み
            self._load_ef_sprites()
            
            return True
            
        except Exception as e:
            print(f"抽出済みスプライト読み込みエラー: {e}")
            return False
    
    def _load_plist_offset_info(self, sprite_dir: str):
        """元のplistからoffset情報を読み込み（抽出済みスプライト用）"""
        try:
            # sprite_dir (例: extracted_sprites/ava001_1) からアバター名を抽出
            avatar_name = Path(sprite_dir).name  # ava001_1
            
            # 元のplistファイルのパスを推定
            original_plist = f"data/avatar/{avatar_name}/img/{avatar_name}.plist"
            
            if not Path(original_plist).exists():
                print(f"元のplistファイルが見つかりません: {original_plist}")
                return
            
            from plist_parser import PlistParser
            plist_data = PlistParser.parse_plist_file(original_plist)
            
            if not plist_data:
                print("plist解析に失敗しました")
                return
            
            self.plist_data = plist_data
            print(f"plistのoffset情報を読み込み: {len(plist_data.frames)} フレーム")
            
        except Exception as e:
            print(f"plist offset情報読み込みエラー: {e}")
    
    def _load_ef_sprites(self):
        """efフォルダからエフェクトスプライトを読み込み"""
        ef_path = Path("data/avatar/ef")
        if not ef_path.exists():
            return
        
        ef_sprite_count = 0
        
        # ef配下の各サブフォルダを探索
        for ef_subdir in ef_path.iterdir():
            if ef_subdir.is_dir():
                for png_file in ef_subdir.glob("*.png"):
                    try:
                        sprite_img = Image.open(str(png_file))
                        sprite_name = png_file.stem  # .pngを除いたファイル名
                        self.sprites[sprite_name] = sprite_img
                        ef_sprite_count += 1
                    except Exception as e:
                        print(f"efスプライト読み込みエラー ({png_file}): {e}")
        
        print(f"efスプライト読み込み完了: {ef_sprite_count} 個")
    
    def load_motion_data(self, mot_file: str) -> bool:
        """モーションデータを読み込み"""
        self.motion_data = MotParser.parse_mot_file(mot_file)
        return self.motion_data is not None
    
    def render_frame(self, canvas: tk.Canvas, frame_index: int) -> None:
        """指定フレームをキャンバスに描画"""
        if not self.motion_data or frame_index >= len(self.motion_data.frames):
            return
        
        # キャンバスクリア
        canvas.delete("all")
        
        # 背景
        canvas.create_rectangle(0, 0, self.canvas_width, self.canvas_height, 
                              fill='lightgray', outline='')
        
        # フレームデータ取得
        frame_layers = self.motion_data.frames[frame_index]
        
        # レイヤーを描画（元実装と同じ順序）
        for layer_idx, matrix in enumerate(frame_layers):
            self._render_layer(canvas, matrix, layer_idx)
    
    def _render_layer(self, canvas: tk.Canvas, matrix: SwfAnimMatrix, layer_idx: int) -> None:
        """単一レイヤーを描画"""
        # スプライト名からファイル名を推定
        sprite_name = matrix.mc_name
        
        # モーション名からスプライト名へのマッピング
        actual_sprite_name = self._map_motion_name_to_sprite(sprite_name)
        
        # パーツ表示制御チェック（外部から設定可能）
        if hasattr(self, 'part_visibility_filter') and self.part_visibility_filter:
            if sprite_name in self.part_visibility_filter and not self.part_visibility_filter[sprite_name]:
                return  # このパーツは非表示
        
        # 元実装の正確な座標変換
        # 重要：位置はアフィン変換の一部として処理される
        # アフィン変換: (tx, -ty + stageHeight)
        # mainNodeは(0,0)に配置、SwfAnimNodeは中央アンカー
        
        canvas_center_x = self.canvas_width // 2
        canvas_center_y = self.canvas_height // 2
        
        # アフィン変換による位置（元実装準拠）
        transform_x = matrix.tx
        transform_y = -matrix.ty + self.motion_data.stage_height
        
        # 正確な座標変換（座標系分析結果に基づく）
        # SwfAnimNodeの中央を基準とした直接変換
        pos_x = canvas_center_x + (transform_x - self.motion_data.stage_width // 2)
        pos_y = canvas_center_y - transform_y + (self.motion_data.stage_height // 2)
        
        # plistのoffset情報を適用（Cocos2D-Xの createWithSpriteFrameName 相当）
        plist_offset_x, plist_offset_y = self._get_plist_offset(sprite_name)
        pos_x -= plist_offset_x
        pos_y -= plist_offset_y
        
        # パーツ別個別補正を適用（実測ベース） - 一時的に無効化
        # part_correction_x, part_correction_y = self._get_part_correction(actual_sprite_name)
        # pos_x += part_correction_x
        # pos_y += part_correction_y
        
        if PIL_AVAILABLE and actual_sprite_name in self.sprites:
            # 実際のスプライト画像を描画
            sprite_img = self.sprites[actual_sprite_name]
            
            # 元実装のアフィン変換を適用
            try:
                transformed_img = self._apply_precise_cocos2dx_transform(sprite_img, matrix)
                photo = ImageTk.PhotoImage(transformed_img)
                
                # 元実装の動的アンカーポイント計算（修正版：回転前に計算）
                if matrix.x < 0 and matrix.y < 0:
                    anchor_x = matrix.x / matrix.w * -1  # 0.0-1.0
                    anchor_y = 1 - matrix.y / matrix.h * -1  # 0.0-1.0
                    
                    # 回転前の元サイズでアンカーオフセットを計算
                    orig_w, orig_h = sprite_img.size
                    orig_offset_x = orig_w * (anchor_x - 0.5)
                    orig_offset_y = orig_h * (anchor_y - 0.5)
                    
                    # 回転角度を取得
                    import math
                    rotation_angle = math.atan2(matrix.b, matrix.a) * 180 / math.pi
                    
                    # 回転がある場合、オフセットも回転
                    if abs(rotation_angle) > 0.1:
                        cos_r = math.cos(math.radians(rotation_angle))
                        sin_r = math.sin(math.radians(rotation_angle))
                        rotated_offset_x = orig_offset_x * cos_r - orig_offset_y * sin_r
                        rotated_offset_y = orig_offset_x * sin_r + orig_offset_y * cos_r
                    else:
                        rotated_offset_x = orig_offset_x
                        rotated_offset_y = orig_offset_y
                    
                    canvas.create_image(pos_x + rotated_offset_x, pos_y + rotated_offset_y, image=photo, anchor='center')
                else:
                    # デフォルトは中央アンカー
                    canvas.create_image(pos_x, pos_y, image=photo, anchor='center')
                
                # 参照を保持（ガベージコレクション防止）
                canvas.image_refs = getattr(canvas, 'image_refs', [])
                canvas.image_refs.append(photo)
            except Exception as e:
                print(f"画像描画エラー ({sprite_name}): {e}")
                self._render_placeholder(canvas, pos_x, pos_y, sprite_name, 20)
        else:
            # プレースホルダー描画
            size = 20
            if matrix.w > 0 and matrix.h > 0:
                size = min(int(matrix.w), int(matrix.h)) // 2
            self._render_placeholder(canvas, pos_x, pos_y, sprite_name, size)
    
    def _map_motion_name_to_sprite(self, motion_name: str) -> str:
        """モーション名からスプライト名にマッピング"""
        # アバターIDを動的に取得
        avatar_prefix = self._get_current_avatar_prefix()
        
        # 共通パターンをマッピング
        name_mapping = {
            'ar_left': f'{avatar_prefix}ar_left',
            'ar_right': f'{avatar_prefix}ar_right', 
            'ar_left_hand': f'{avatar_prefix}ar_left_hand',
            'ar_right_hand': f'{avatar_prefix}ar_right_hand',
            'bo_body': f'{avatar_prefix}bo_body',
            'fa_face': f'{avatar_prefix}fa_face',
            'fa_face2': f'{avatar_prefix}fa_face2',
            'fa_face4': f'{avatar_prefix}fa_face4',
            'le_left': f'{avatar_prefix}le_left',
            'le_right': f'{avatar_prefix}le_right',
            'le_left_ankle': f'{avatar_prefix}le_left_ankle',
            'le_right_ankle': f'{avatar_prefix}le_right_ankle',
            'wp_left': f'{avatar_prefix}wp_left',
            'wp_right': f'{avatar_prefix}wp_right'
        }
        
        # 直接マッピングがあれば使用
        if motion_name in name_mapping:
            return name_mapping[motion_name]
        
        # マッピングがない場合（エフェクト等）はそのまま返す
        return motion_name
    
    def _get_current_avatar_prefix(self) -> str:
        """現在読み込まれているアバターの接頭辞を取得"""
        if not self.sprites:
            return "ava000_1_"
        
        # sprites辞書からavatarスプライトを検索
        for sprite_name in self.sprites.keys():
            if sprite_name.startswith('ava') and '_ar_' in sprite_name:
                # "ava001_1_ar_left" -> "ava001_1_"
                parts = sprite_name.split('_')
                if len(parts) >= 3:
                    return f"{parts[0]}_{parts[1]}_"
        
        return "ava000_1_"  # デフォルト
    
    def _get_plist_offset(self, sprite_name: str) -> tuple[float, float]:
        """plistからスプライトのoffset情報を取得"""
        if not self.plist_data or not self.plist_data.frames:
            return (0.0, 0.0)
        
        # スプライト名を正規化 (ava001_1_ar_left -> ava001_1_ar_left.png)
        plist_key = sprite_name if sprite_name.endswith('.png') else f"{sprite_name}.png"
        
        if plist_key in self.plist_data.frames:
            frame = self.plist_data.frames[plist_key]
            # Cocos2D-Xではoffset_x, offset_yがスプライト描画位置に影響する
            # Y座標は座標系の違いを考慮して反転
            return (float(frame.offset_x), -float(frame.offset_y))
        
        return (0.0, 0.0)
    
    def _get_part_correction(self, part_name: str) -> tuple[float, float]:
        """パーツ別個別補正テーブル（ava001_1ベース測定値）"""
        
        # 参考画像との比較による実測補正値
        corrections = {
            # 影・足周り
            'ef_shadow_m': (0.0, 42.5),
            
            # 体幹部
            'bo_body': (-8.0, 0.8),
            'fa_face': (-4.0, -65.5),
            'fa_face2': (-4.0, -65.5),  # 顔パーツは同様の補正
            'fa_face3': (-4.0, -65.5),
            'fa_face4': (-4.0, -65.5),
            
            # 腕・手周り
            'ar_right': (70.0, 14.0),
            'ar_left': (-70.0, 14.0),
            'ar_right_hand': (63.0, -45.8),
            'ar_left_hand': (-63.0, -45.8),  # 左右対称と仮定
            
            # 脚周り
            'le_right': (0.0, 0.0),    # 基準として補正なし
            'le_left': (0.0, 0.0),
            'le_right_ankle': (0.0, 0.0),
            'le_left_ankle': (0.0, 0.0),
            
            # 武器・装備
            'wp_left': (-63.0, -45.8),   # 左手武器は左右反転
            'wp_right': (63.0, -45.8),   # 右手武器
        }
        
        # パーツ名の正規化（接頭辞を除去）
        normalized_name = part_name
        for prefix in ['ava000_1_', 'ava001_1_', 'ava002_1_', 'ava003_1_']:
            if part_name.startswith(prefix):
                normalized_name = part_name[len(prefix):]
                break
        
        return corrections.get(normalized_name, (0.0, 0.0))
    
    def _apply_cocos2dx_transform(self, sprite_img: Image.Image, matrix: 'SwfAnimMatrix') -> Image.Image:
        """Cocos2D-X風のアフィン変換を適用（numpy不要版）"""
        # 元のCocos2D-X実装:
        # CCAffineTransform affineTransform = __CCAffineTransformMake(
        #     matrix->getA(),     -matrix->getB(),
        #     -matrix->getC(),    matrix->getD(),
        #     matrix->getTx(),
        #     -matrix->getTy()+swfMotionData->getStageHeight()
        # );
        
        # アフィン変換行列の要素
        a, b, c, d = matrix.a, -matrix.b, -matrix.c, matrix.d
        
        # スケール計算
        scale_x = math.sqrt(a * a + c * c)
        scale_y = math.sqrt(b * b + d * d)
        
        # 回転角度計算
        rotation = math.atan2(b, a) * 180 / math.pi
        
        # 簡単な変換: スケール + 回転
        if abs(scale_x - 1.0) > 0.01 or abs(scale_y - 1.0) > 0.01:
            new_width = max(1, int(sprite_img.width * scale_x))
            new_height = max(1, int(sprite_img.height * scale_y))
            sprite_img = sprite_img.resize((new_width, new_height), Image.LANCZOS)
        
        if abs(rotation) > 0.1:  # 0.1度以上の回転があれば適用
            sprite_img = sprite_img.rotate(rotation, expand=True)
        
        return sprite_img
    
    def _apply_precise_cocos2dx_transform(self, sprite_img: Image.Image, matrix: 'SwfAnimMatrix') -> Image.Image:
        """元実装SwfAnimNode.cppの正確なアフィン変換を再現"""
        # 元実装のアフィン変換行列:
        # CCAffineTransform affineTransform = __CCAffineTransformMake(
        #     matrix->getA(),     -matrix->getB(),
        #     -matrix->getC(),    matrix->getD(),
        #     matrix->getTx(),
        #     -matrix->getTy()+swfMotionData->getStageHeight()
        # );
        
        # アフィン変換行列の要素（元実装通り）
        a, b, c, d = matrix.a, -matrix.b, -matrix.c, matrix.d
        
        # スケール計算（元実装の方式）
        scale_x = math.sqrt(a * a + c * c)
        scale_y = math.sqrt(b * b + d * d)
        
        # 回転角度計算（元実装の方式）
        # Cocos2D-X: atan2(-matrix->getB(), matrix->getA())
        rotation = math.atan2(b, a) * 180 / math.pi
        
        # 変換適用（安定性を考慮）
        transformed_img = sprite_img
        
        # スケール適用
        if abs(scale_x - 1.0) > 0.01 or abs(scale_y - 1.0) > 0.01:
            new_width = max(1, int(transformed_img.width * scale_x))
            new_height = max(1, int(transformed_img.height * scale_y))
            transformed_img = transformed_img.resize((new_width, new_height), Image.LANCZOS)
        
        # 回転適用
        if abs(rotation) > 0.1:  # 0.1度以上の回転があれば適用
            transformed_img = transformed_img.rotate(rotation, expand=True)
        
        return transformed_img
    
    def _render_placeholder(self, canvas: tk.Canvas, x: int, y: int, name: str, size: int) -> None:
        """プレースホルダー描画"""
        # 色を名前から決定
        color_idx = hash(name) % 6
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown']
        color = colors[color_idx]
        
        # 矩形描画
        canvas.create_rectangle(x - size//2, y - size//2, x + size//2, y + size//2,
                              fill=color, outline='black', width=1)
        
        # 名前描画（短縮版）
        short_name = name[:8] if len(name) > 8 else name
        canvas.create_text(x, y, text=short_name, fill='white', font=('Arial', 8))


class AnimationPlayer:
    """メインのアニメーションプレイヤー"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Avatar Animation Player")
        self.root.geometry("800x700")
        
        # 変数
        self.current_avatar_dir = None
        self.current_mot_file = None
        self.current_frame = tk.IntVar(value=0)
        self.is_playing = False
        self.play_timer = None
        
        # レンダラー
        self.renderer = AnimationRenderer()
        
        # パーツ表示制御用の辞書
        self.part_visibility = {}
        self.part_checkboxes = {}
        
        # UI構築
        self._create_ui()
        
        # デフォルトデータ読み込み試行
        default_avatar = "data/avatar/ava001_1"
        if Path(default_avatar).exists():
            self.load_avatar_directory(default_avatar)
    
    def _create_ui(self):
        """UI要素を作成"""
        # ウィンドウサイズを拡大
        self.root.geometry("1000x700")
        
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 左右分割
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ファイル選択フレーム（左側）
        file_frame = ttk.LabelFrame(left_frame, text="ファイル選択", padding="5")
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(file_frame, text="アバター選択", 
                  command=self.select_avatar_directory).grid(row=0, column=0, padx=5)
        
        self.avatar_label = ttk.Label(file_frame, text="アバター: 未選択")
        self.avatar_label.grid(row=0, column=1, padx=10, sticky=tk.W)
        
        # モーション選択フレーム（左側）
        motion_frame = ttk.LabelFrame(left_frame, text="アニメーション選択", padding="5")
        motion_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.motion_combo = ttk.Combobox(motion_frame, state="readonly", width=40)
        self.motion_combo.grid(row=0, column=0, padx=5)
        self.motion_combo.bind('<<ComboboxSelected>>', self.on_motion_selected)
        
        # キャンバス（左側）
        canvas_frame = ttk.LabelFrame(left_frame, text="アニメーションプレビュー", padding="5")
        canvas_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.canvas = tk.Canvas(canvas_frame, width=400, height=400, bg='white')
        self.canvas.grid(row=0, column=0)
        
        # パーツ制御フレーム（右側）
        parts_frame = ttk.LabelFrame(right_frame, text="パーツ表示制御", padding="5")
        parts_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # パーツリスト用のスクロール可能フレーム
        self.parts_canvas = tk.Canvas(parts_frame, width=250, height=500)
        parts_scrollbar = ttk.Scrollbar(parts_frame, orient="vertical", command=self.parts_canvas.yview)
        self.parts_scrollable_frame = ttk.Frame(self.parts_canvas)
        
        self.parts_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.parts_canvas.configure(scrollregion=self.parts_canvas.bbox("all"))
        )
        
        self.parts_canvas.create_window((0, 0), window=self.parts_scrollable_frame, anchor="nw")
        self.parts_canvas.configure(yscrollcommand=parts_scrollbar.set)
        
        self.parts_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        parts_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # コントロールフレーム（左側）
        control_frame = ttk.LabelFrame(left_frame, text="再生コントロール", padding="5")
        control_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 再生ボタン
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=0, columnspan=3, pady=5)
        
        ttk.Button(button_frame, text="再生", command=self.play_animation).grid(row=0, column=0, padx=2)
        ttk.Button(button_frame, text="停止", command=self.stop_animation).grid(row=0, column=1, padx=2)
        ttk.Button(button_frame, text="前フレーム", command=self.prev_frame).grid(row=0, column=2, padx=2)
        ttk.Button(button_frame, text="次フレーム", command=self.next_frame).grid(row=0, column=3, padx=2)
        
        # フレームスライダー
        self.frame_scale = ttk.Scale(control_frame, from_=0, to=0, 
                                   variable=self.current_frame, orient=tk.HORIZONTAL,
                                   command=self.on_frame_changed)
        self.frame_scale.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # フレーム情報
        self.frame_info = ttk.Label(control_frame, text="フレーム: 0 / 0")
        self.frame_info.grid(row=2, column=0, pady=5)
        
        # Spine エキスポートフレーム
        export_frame = ttk.LabelFrame(main_frame, text="Spine エキスポート", padding="5")
        export_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(export_frame, text="Spine形式でエキスポート", 
                  command=self.export_to_spine).grid(row=0, column=0, padx=5)
        
        self.export_status = ttk.Label(export_frame, text="")
        self.export_status.grid(row=0, column=1, padx=10, sticky=tk.W)
        
        # グリッド重み設定
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        control_frame.columnconfigure(0, weight=1)
    
    def select_avatar_directory(self):
        """アバターディレクトリを選択"""
        directory = filedialog.askdirectory(title="アバターディレクトリを選択")
        if directory:
            self.load_avatar_directory(directory)
    
    def load_avatar_directory(self, avatar_dir: str):
        """アバターディレクトリを読み込み"""
        avatar_path = Path(avatar_dir)
        
        # スプライトデータ読み込み（抽出されたスプライトディレクトリを優先）
        avatar_name = avatar_path.name
        extracted_sprite_dir = f"extracted_sprites/{avatar_name}"
        
        if Path(extracted_sprite_dir).exists():
            sprite_success = self.renderer.load_sprite_data(extracted_sprite_dir)
            print(f"抽出済みスプライトを読み込み: {extracted_sprite_dir}")
        else:
            sprite_success = self.renderer.load_sprite_data(avatar_dir)
            print(f"元スプライトディレクトリを読み込み: {avatar_dir}")
        
        if not sprite_success:
            messagebox.showerror("エラー", f"スプライトデータの読み込みに失敗しました: {avatar_dir}")
            return
        
        # .motファイル一覧を取得
        mot_files = list(avatar_path.glob("*.mot"))
        if not mot_files:
            messagebox.showerror("エラー", f".motファイルが見つかりません: {avatar_dir}")
            return
        
        # UI更新
        self.current_avatar_dir = avatar_dir
        self.avatar_label.config(text=f"アバター: {avatar_path.name}")
        
        # モーションリスト更新
        motion_names = [mot_file.stem for mot_file in mot_files]
        self.motion_combo['values'] = motion_names
        if motion_names:
            self.motion_combo.set(motion_names[0])
            self.load_motion(str(mot_files[0]))
    
    def on_motion_selected(self, event):
        """モーション選択時の処理"""
        if not self.current_avatar_dir:
            return
        
        motion_name = self.motion_combo.get()
        mot_file = Path(self.current_avatar_dir) / f"{motion_name}.mot"
        
        if mot_file.exists():
            self.load_motion(str(mot_file))
    
    def load_motion(self, mot_file: str):
        """モーションファイルを読み込み"""
        if not self.renderer.load_motion_data(mot_file):
            messagebox.showerror("エラー", f"モーションデータの読み込みに失敗しました: {mot_file}")
            return
        
        self.current_mot_file = mot_file
        
        # パーツリストを更新
        self._update_parts_list()
        
        # フレームスライダー更新
        total_frames = len(self.renderer.motion_data.frames)
        self.frame_scale.config(to=max(0, total_frames - 1))
        self.current_frame.set(0)
        self.update_frame_info()
        
        # 最初のフレームを表示
        self.render_current_frame()
    
    def on_frame_changed(self, value):
        """フレーム変更時の処理"""
        self.update_frame_info()
        self.render_current_frame()
    
    def update_frame_info(self):
        """フレーム情報表示更新"""
        if self.renderer.motion_data:
            total = len(self.renderer.motion_data.frames)
            current = self.current_frame.get()
            self.frame_info.config(text=f"フレーム: {current + 1} / {total}")
        else:
            self.frame_info.config(text="フレーム: 0 / 0")
    
    def render_current_frame(self):
        """現在のフレームを描画"""
        frame_index = self.current_frame.get()
        self.renderer.render_frame(self.canvas, frame_index)
    
    def play_animation(self):
        """アニメーション再生"""
        if not self.renderer.motion_data:
            return
        
        self.is_playing = True
        self._animate()
    
    def stop_animation(self):
        """アニメーション停止"""
        self.is_playing = False
        if self.play_timer:
            self.root.after_cancel(self.play_timer)
            self.play_timer = None
    
    def _animate(self):
        """アニメーション更新処理"""
        if not self.is_playing or not self.renderer.motion_data:
            return
        
        # 次フレームへ
        current = self.current_frame.get()
        total = len(self.renderer.motion_data.frames)
        
        next_frame = (current + 1) % total
        self.current_frame.set(next_frame)
        
        self.update_frame_info()
        self.render_current_frame()
        
        # タイマー設定（FPSに基づく）
        fps = 1.0 / self.renderer.motion_data.par_sec if self.renderer.motion_data.par_sec > 0 else 24.0
        delay = int(1000 / fps)  # ミリ秒
        
        self.play_timer = self.root.after(delay, self._animate)
    
    def prev_frame(self):
        """前フレーム"""
        if not self.renderer.motion_data:
            return
        
        current = self.current_frame.get()
        total = len(self.renderer.motion_data.frames)
        prev_frame = (current - 1) % total
        self.current_frame.set(prev_frame)
    
    def next_frame(self):
        """次フレーム"""
        if not self.renderer.motion_data:
            return
        
        current = self.current_frame.get()
        total = len(self.renderer.motion_data.frames)
        next_frame = (current + 1) % total
        self.current_frame.set(next_frame)
    
    def export_to_spine(self):
        """Spine形式でエキスポート"""
        if not self.current_avatar_dir or not self.current_mot_file:
            messagebox.showerror("エラー", "アバターとモーションを選択してください")
            return
        
        # 出力ディレクトリ選択
        output_dir = filedialog.askdirectory(title="Spine エキスポート先を選択")
        if not output_dir:
            return
        
        try:
            self.export_status.config(text="エキスポート中...")
            self.root.update()
            
            # Spine エキスポート処理を実行
            success = self._do_spine_export(output_dir)
            
            if success:
                self.export_status.config(text="エキスポート完了!")
                messagebox.showinfo("完了", f"Spine データを {output_dir} にエキスポートしました")
            else:
                self.export_status.config(text="エキスポート失敗")
                messagebox.showerror("エラー", "エキスポートに失敗しました")
        
        except Exception as e:
            self.export_status.config(text="エラー発生")
            messagebox.showerror("エラー", f"エキスポート中にエラーが発生しました: {e}")
    
    def _do_spine_export(self, output_dir: str) -> bool:
        """実際のSpineエキスポート処理"""
        try:
            # プロジェクト名を生成
            avatar_path = Path(self.current_avatar_dir)
            project_name = avatar_path.name
            
            # Spineエキスポータを使用
            exporter = SpineExporter()
            success = exporter.export_avatar_to_spine(
                self.current_avatar_dir, 
                output_dir, 
                project_name
            )
            
            return success
            
        except Exception as e:
            print(f"Spineエキスポート処理エラー: {e}")
            return False
    
    def _update_parts_list(self):
        """パーツリストを更新"""
        # 既存のウィジェットをクリア
        for widget in self.parts_scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.renderer.motion_data:
            return
        
        # 全フレームから出現するパーツ名を収集
        all_parts = set()
        for frame_layers in self.renderer.motion_data.frames:
            for matrix in frame_layers:
                all_parts.add(matrix.mc_name)
        
        # パーツをソートして表示
        sorted_parts = sorted(all_parts)
        
        # 全選択/全解除ボタン
        button_frame = ttk.Frame(self.parts_scrollable_frame)
        button_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(button_frame, text="全選択", command=self._select_all_parts).grid(row=0, column=0, padx=2)
        ttk.Button(button_frame, text="全解除", command=self._deselect_all_parts).grid(row=0, column=1, padx=2)
        
        # パーツごとのチェックボックス
        self.part_checkboxes = {}
        for i, part_name in enumerate(sorted_parts):
            var = tk.BooleanVar(value=True)  # デフォルトは表示
            self.part_visibility[part_name] = True
            
            checkbox = ttk.Checkbutton(
                self.parts_scrollable_frame, 
                text=part_name, 
                variable=var,
                command=lambda p=part_name, v=var: self._toggle_part_visibility(p, v)
            )
            checkbox.grid(row=i+1, column=0, sticky=tk.W, padx=5, pady=1)
            self.part_checkboxes[part_name] = var
    
    def _select_all_parts(self):
        """全パーツを表示"""
        for part_name, var in self.part_checkboxes.items():
            var.set(True)
            self.part_visibility[part_name] = True
        self.renderer.part_visibility_filter = self.part_visibility
        self.render_current_frame()
    
    def _deselect_all_parts(self):
        """全パーツを非表示"""
        for part_name, var in self.part_checkboxes.items():
            var.set(False)
            self.part_visibility[part_name] = False
        self.renderer.part_visibility_filter = self.part_visibility
        self.render_current_frame()
    
    def _toggle_part_visibility(self, part_name: str, var: tk.BooleanVar):
        """パーツの表示/非表示を切り替え"""
        self.part_visibility[part_name] = var.get()
        # Rendererに表示フィルタを設定
        self.renderer.part_visibility_filter = self.part_visibility
        self.render_current_frame()
    
    def run(self):
        """アプリケーション実行"""
        self.root.mainloop()


def main():
    """メイン実行"""
    if not PIL_AVAILABLE:
        print("警告: Pillowライブラリが見つかりません")
        print("インストールコマンド: pip install Pillow")
        print("画像表示機能は制限されます")
    
    app = AnimationPlayer()
    app.run()


if __name__ == "__main__":
    main()