#!/usr/bin/env python3
"""
素早いテスト
"""

try:
    from PIL import Image, ImageTk
    import tkinter as tk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from animation_player import AnimationRenderer

def quick_test():
    """素早いテスト"""
    if not PIL_AVAILABLE:
        print("PIL/Tkinterが必要です")
        return
    
    # レンダラー初期化
    renderer = AnimationRenderer()
    
    # データ読み込み
    avatar_dir = "data/avatar/ava000_1"
    print("データ読み込み中...")
    renderer.load_sprite_data(avatar_dir)
    renderer.load_motion_data(f"{avatar_dir}/idle_ava000_1.mot")
    
    # Tkinterウィンドウ作成
    root = tk.Tk()
    root.title("Quick Test")
    root.geometry("500x500")
    
    # キャンバス作成
    canvas = tk.Canvas(root, width=400, height=400, bg='lightgray')
    canvas.pack(pady=20)
    
    # 描画テスト
    print("フレーム0を描画...")
    renderer.render_frame(canvas, 0)
    
    # 描画されたスプライト数を表示
    layer_count = len(renderer.motion_data.frames[0])
    found_sprites = sum(1 for matrix in renderer.motion_data.frames[0] 
                       if renderer._map_motion_name_to_sprite(matrix.mc_name) in renderer.sprites)
    
    print(f"総レイヤー数: {layer_count}")
    print(f"見つかったスプライト: {found_sprites}")
    
    # 終了ボタン
    tk.Button(root, text="終了", command=root.quit).pack()
    
    # メインループ
    root.mainloop()

if __name__ == "__main__":
    quick_test()