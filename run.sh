#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"

# 1. 仮想環境のセットアップ
if [ ! -d "venv" ]; then
    echo "=== Creating virtual environment ==="
    python3 -m venv venv
fi

echo "=== Installing dependencies ==="
source venv/bin/activate
pip install -q -r requirements.txt

# 2. ヒット曲リストの取得（Wikipediaスクレイピング）
echo ""
echo "=== Scraping Billboard Year-End Hot 100 ==="
python scrape_billboard.py

# 3. 音声データの収集と分析
echo ""
echo "=== Collecting audio data (this may take 30-40 minutes) ==="
echo "    Requires: yt-dlp, ffmpeg"
command -v yt-dlp >/dev/null 2>&1 || { echo "ERROR: yt-dlp is not installed"; exit 1; }
command -v ffmpeg >/dev/null 2>&1 || { echo "ERROR: ffmpeg is not installed"; exit 1; }
python collect_data.py

# 4. 可視化
echo ""
echo "=== Generating charts ==="
python visualize.py

echo ""
echo "=== Done ==="
echo "Results:"
echo "  data/audio_features.csv  - Raw analysis data"
echo "  docs/images/             - Individual charts"
echo "  docs/analysis.md         - Analysis report"
