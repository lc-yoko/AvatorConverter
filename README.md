# AvatorConverter

CLAUDE.mdに記載のSwfAnimNodeアーキテクチャを基に実装された、.motファイル（SWFモーションデータ）変換ツールです。

元データをプレビューできるプレイヤーツールと、Spine形式への高品質なエキスポート機能を提供します。

## 主な機能

- **アニメーションプレイヤー**: 元データをそのまま確認できるGUIプレイヤー
- **.motファイル解析**: zlib圧縮されたバイナリデータの完全解析
- **plist画像分解**: テクスチャアトラスから個別パーツへの分解
- **Spineエキスポート**: プロダクション対応の高品質変換

## ファイル構成

### 主要ツール
- `animation_player.py` - **メインのGUIプレイヤー**（推奨エントリーポイント）
- `spine_exporter.py` - Spine形式エキスポータ（CUI版）

### コアライブラリ
- `mot_parser.py` - .motファイルパーサー
- `plist_parser.py` - Cocos2D-X plistファイルパーサー
- `image_extractor.py` - 画像分解ツール

### レガシー
- `converter.py` - 汎用コンバータ（JSON/CSV/基本Spine形式）

## 使用方法

### 1. アニメーションプレイヤー（推奨）

```bash
py animation_player.py
```

#### プレイヤー機能
- **アバター選択**: アバターディレクトリを選択
- **アニメーション切替**: ドロップダウンでアニメーションを選択
- **リアルタイム再生**: 元データと同じFPSで再生
- **フレーム操作**: スライダーや前/次ボタンでフレーム単位制御
- **Spineエキスポート**: GUIから直接Spine形式でエキスポート

#### プレイヤーの使い方
1. 「アバター選択」で `data/avatar/ava000_1` を選択
2. アニメーションドロップダウンから `idle_ava000_1` を選択
3. 「再生」ボタンでアニメーション確認
4. 「Spine形式でエキスポート」でSpineデータを生成

### 2. Spineエキスポート（CUI版）

```bash
py spine_exporter.py data/avatar/ava000_1 -o output/spine -n ava000_1
```

## Spineエキスポート出力

### 出力構成
```
output/
├── ava000_1.json          # プロジェクト用JSONファイル
├── images/                # パーツ分PNGファイル
│   ├── ava000_1_ar_left.png
│   ├── ava000_1_ar_right.png
│   └── ...
├── idle_ava000_1.txt      # アニメーション用テキストファイル
├── attack_a_ava000_1.txt
└── ...
```

### プロジェクトファイル（.json）
- Spine 4.0.00形式
- ボーン階層定義
- スロット・アタッチメント設定
- スキン定義

### アニメーションファイル（.txt）
- アニメーションメタデータ（フレーム数、FPS、時間）
- JSON形式のタイムラインデータ
- ボーン変換（平行移動、スケール、回転）
- カラー変換（必要時）

### 画像ファイル
- plistから自動分解された個別パーツ
- PNG形式、透明度付き
- 元のサイズとオフセット情報保持

## データ構造

### 対応形式
- **入力**: .motファイル（zlib圧縮）+ plist/png スプライトシート
- **出力**: Spine JSON + 個別PNG + アニメーションテキスト

### 解析データ
- **SwfMotionData**: 24FPS、ステージサイズ300x300
- **SwfAnimMatrix**: 各レイヤーの変換行列とプロパティ
- **SpriteFrame**: plistから抽出されたスプライト情報

## 実行例

### プレイヤーでの確認とエキスポート
```bash
# GUIプレイヤー起動
py animation_player.py

# → GUIで確認後、Spineエキスポートボタンでエキスポート
# → output/spine_export/ にSpineデータ一式が生成される
```

### CUIでの一括エキスポート
```bash
# 特定アバターをSpine形式でエキスポート
py spine_exporter.py data/avatar/ava000_1 -o output/ava000_1_spine -n ava000_1

# 出力結果確認
ls output/ava000_1_spine/
# → ava000_1.json images/ idle_ava000_1.txt attack_a_ava000_1.txt ...
```

## 動作確認済み

- **アバター**: ava000_1 （13パーツ）
- **アニメーション**: idle, attack_a, attack_b, damage, fight, guard, walk, weak (9種類)
- **フレーム数**: 16-108フレーム（アニメーションにより異なる）
- **FPS**: 24FPS統一

## 技術詳細

### アーキテクチャ基盤
CLAUDE.mdに記載された以下のアーキテクチャに基づいて実装：

- **SwfAnimNode系**: 元のCocos2D-X実装との完全互換性
- **ByteReader**: リトルエンディアン、長さプレフィックス文字列対応
- **zlib展開**: 圧縮された.motファイルの正確な展開
- **変換行列処理**: アフィン変換とカラー変換の完全対応

### Spine互換性
- Spine 4.0.00形式準拠
- ボーンベースアニメーション
- タイムラインキーフレーム
- スキン・アタッチメントシステム

このツールにより、元のSWFアニメーションアセットを現代的なSpine形式に移行し、様々なゲームエンジンで活用できます。