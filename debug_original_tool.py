#!/usr/bin/env python3
"""
元ツールの動作を詳細にデバッグする計画

必要な情報を特定して、元ツールから直接取得する
"""

def identify_missing_information():
    """不足している情報を特定"""
    
    print("=== 元ツール再現に必要な情報 ===")
    
    missing_info = [
        "1. 元ツールの実際の座標出力値",
        "2. HelloWorldSceneでの実際の配置座標", 
        "3. mainNodeの実際の位置",
        "4. 各スプライトの最終描画座標",
        "5. アフィン変換の実際の適用結果"
    ]
    
    for info in missing_info:
        print(f"  {info}")
    
    print("\n=== 取得方法 ===")
    
    methods = [
        "A. 元ツール（Cocos2D-X）にログ出力を追加",
        "B. 各座標計算ステップでCCLOG出力",
        "C. 最終スプライト位置をファイル出力",  
        "D. Python実装と1:1で比較"
    ]
    
    for method in methods:
        print(f"  {method}")

def propose_debugging_approach():
    """デバッグアプローチの提案"""
    
    print("\n=== 推奨アプローチ ===")
    
    print("1. 元Cocos2D-Xツールの修正:")
    print("   SwfAnimNode.cpp にログ出力を追加")
    print("   - 各スプライトの最終位置")
    print("   - アフィン変換行列の値")
    print("   - 実際の描画座標")
    
    print("\n2. 同一データでの比較:")
    print("   - 元ツール: ava001_1/idle → 座標ログ出力")
    print("   - Python実装: 同じデータ → 座標比較")
    print("   - 差分を1つずつ特定・修正")
    
    print("\n3. 段階的検証:")
    print("   - まず1つのスプライト(ef_shadow_m)のみで完全一致")
    print("   - 次に全スプライトで一致")
    print("   - 最後にアニメーション動作で一致")

def analyze_cocos2dx_source():
    """元ソースコードの再分析"""
    
    print("\n=== 見落としている可能性のあるコード ===")
    
    potential_issues = [
        "CCNode::setPosition() の隠れた呼び出し",
        "CCSpriteFrameCache の内部動作",
        "CCSprite::createWithSpriteFrameName の詳細実装",
        "座標系変換の隠れたステップ",
        "Cocos2D-Xの内部座標正規化"
    ]
    
    for issue in potential_issues:
        print(f"  - {issue}")
    
    print("\n=== 検証すべき仮説 ===")
    
    hypotheses = [
        "mainNodeの位置が(0,0)ではない",
        "SwfAnimNodeの配置方法に見落としがある", 
        "アフィン変換の適用順序が違う",
        "座標系の基準点が想定と異なる",
        "plistの座標情報の解釈が間違っている"
    ]
    
    for hypothesis in hypotheses:
        print(f"  - {hypothesis}")

if __name__ == "__main__":
    identify_missing_information()
    propose_debugging_approach()
    analyze_cocos2dx_source()