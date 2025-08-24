#!/usr/bin/env python3
"""
シンプルな画像表示テスト
"""

try:
    from PIL import Image, ImageTk
    import tkinter as tk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from pathlib import Path
from animation_player import AnimationRenderer

def test_image_display():
    """画像表示テスト"""
    if not PIL_AVAILABLE:
        print("PIL/Tkinterが必要です")
        return
    
    # レンダラー初期化
    renderer = AnimationRenderer()
    
    # データ読み込み
    avatar_dir = "data/avatar/ava000_1"
    if not renderer.load_sprite_data(avatar_dir):
        print("スプライトデータ読み込み失敗")
        return
    
    if not renderer.load_motion_data(f"{avatar_dir}/idle_ava000_1.mot"):
        print("モーションデータ読み込み失敗")
        return
    
    # Tkinterウィンドウ作成
    root = tk.Tk()
    root.title("Image Display Test")
    root.geometry("500x500")
    
    # キャンバス作成
    canvas = tk.Canvas(root, width=400, height=400, bg='white')
    canvas.pack(pady=20)
    
    # ボタンフレーム
    button_frame = tk.Frame(root)
    button_frame.pack()
    
    current_frame = [0]  # mutable参照用
    
    def draw_frame():
        """現在のフレームを描画"""
        renderer.render_frame(canvas, current_frame[0])
        
    def next_frame():
        """次のフレーム"""
        if renderer.motion_data:
            current_frame[0] = (current_frame[0] + 1) % len(renderer.motion_data.frames)
            draw_frame()
    
    def prev_frame():
        """前のフレーム"""
        if renderer.motion_data:
            current_frame[0] = (current_frame[0] - 1) % len(renderer.motion_data.frames)
            draw_frame()
    
    # ボタン追加
    tk.Button(button_frame, text="前のフレーム", command=prev_frame).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="次のフレーム", command=next_frame).pack(side=tk.LEFT, padx=5)
    
    # 初期描画
    draw_frame()
    
    print(f"画像表示テスト開始")
    print(f"スプライト数: {len(renderer.sprites)}")
    print(f"フレーム数: {len(renderer.motion_data.frames) if renderer.motion_data else 0}")
    
    # メインループ
    root.mainloop()

if __name__ == "__main__":
    test_image_display()