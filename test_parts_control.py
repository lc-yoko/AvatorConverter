#!/usr/bin/env python3
"""
パーツ制御機能のテスト
"""

from animation_player import AnimationPlayer

def test_parts_control():
    """パーツ制御機能のテスト"""
    print("パーツ制御機能付きアニメーションプレイヤーを起動中...")
    app = AnimationPlayer()
    app.run()

if __name__ == "__main__":
    test_parts_control()