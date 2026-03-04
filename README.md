# Music Trend Analyzer

Billboard Year-End Hot 100 のトップ5曲（2000〜2024年、計125曲）の音響特徴量を分析し、25年間の音楽トレンドを可視化するツール。

## 主な発見

- **LoFi化**: スペクトル重心・ロールオフ・帯域幅がすべて低下。ヒット曲の音色が「明るく広帯域」から「暗くウォーム」へシフト
- **ラウドネス・ウォー継続**: RMS音圧が25年間で約3dB上昇。ストリーミング時代でも音圧競争は続く
- **スムーズ化**: ゼロ交差率が22%低下。ノイジーなテクスチャからクリーンでスムーズなプロダクションへ

詳細は [docs/analysis.md](docs/analysis.md) を参照。

## セットアップ

### 前提条件

- Python 3.12+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [ffmpeg](https://ffmpeg.org/)

```bash
# macOS
brew install yt-dlp ffmpeg
```

### 全自動実行

```bash
./run.sh
```

### 手動実行

```bash
# 1. 仮想環境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. ヒット曲リスト取得（Wikipediaスクレイピング）
python scrape_billboard.py

# 3. 音声データ収集・分析（30〜40分）
python collect_data.py

# 4. 可視化
python visualize.py
```

## 可視化のみ（音声取得なし）

`data/audio_features.csv` がリポジトリに含まれているため、可視化だけなら音声取得は不要。

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python visualize.py
```

## ファイル構成

```
├── run.sh                  # 全自動実行スクリプト
├── requirements.txt        # Python依存パッケージ
├── scrape_billboard.py     # Billboardランキングスクレイピング
├── hit_songs.py            # ヒット曲リスト（生成物）
├── collect_data.py         # YouTube音声取得 + librosa分析
├── visualize.py            # グラフ生成
├── data/
│   ├── audio_features.csv  # 分析結果（125曲）
│   ├── billboard_top5.json # スクレイピング生データ
│   └── songs/              # WAVファイル（.gitignore対象）
└── docs/
    ├── analysis.md         # 分析レポート（グラフ埋め込み）
    ├── song_selection.md   # 曲選定基準
    └── images/             # 個別グラフPNG
```

## 分析指標

| 指標 | 意味 |
|------|------|
| RMS Loudness (dB) | 音圧。0に近いほど大きい |
| Spectral Centroid (Hz) | 音の明るさ。高い=HiFi、低い=LoFi |
| Spectral Rolloff (Hz) | エネルギー上限周波数 |
| Spectral Bandwidth (Hz) | 周波数の広がり |
| Tempo (BPM) | テンポ |
| Zero Crossing Rate | ノイズ感・パーカッシブさ |

## 再現性について

- 曲リストはWikipediaのBillboard Year-End Hot 100ページからスクレイピングで取得（ページ構造変更時は要修正）
- 音声はYouTube検索結果の上位1件を使用するため、検索時期により異なる動画が取得される可能性がある
- 同一音源に対するlibrosaの分析結果は決定論的
- `data/audio_features.csv` をリポジトリに含めることで、可視化の再現性を担保

## ライセンス

MIT
