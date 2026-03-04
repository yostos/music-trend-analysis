"""YouTube + librosaによるAudio Features収集スクリプト"""

import os
import csv
import glob
import subprocess
import numpy as np
import librosa
from pathlib import Path

from hit_songs import HIT_SONGS

FEATURE_KEYS = [
    "duration_sec", "tempo", "rms_db",
    "spectral_centroid", "spectral_rolloff",
    "zero_crossing_rate", "spectral_bandwidth",
]

DATA_DIR = Path("data/songs")
OUTPUT_PATH = Path("data/audio_features.csv")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def download_song(title: str, artist: str, out_dir: Path) -> str | None:
    """YouTubeから曲をダウンロードしてWAVパスを返す"""
    query = f"{title} {artist} official"
    pattern = str(out_dir / "%(title)s.%(ext)s")
    result = subprocess.run(
        [
            "yt-dlp", "--no-playlist", "-x",
            "--audio-format", "wav", "--audio-quality", "0",
            "-o", pattern,
            f"ytsearch1:{query}",
            "--max-downloads", "1",
            "--match-filter", "duration < 600",
            "--no-warnings", "-q",
        ],
        capture_output=True, text=True,
    )
    wavs = glob.glob(str(out_dir / "*.wav"))
    if wavs:
        return max(wavs, key=os.path.getmtime)
    return None


def analyze_audio(filepath: str) -> dict:
    """librosaで音声特徴を分析"""
    y, sr = librosa.load(filepath, sr=None)

    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    rms = librosa.feature.rms(y=y)
    rms_db = float(20 * np.log10(np.mean(rms) + 1e-10))
    sc = librosa.feature.spectral_centroid(y=y, sr=sr)
    rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
    zcr = librosa.feature.zero_crossing_rate(y)
    bw = librosa.feature.spectral_bandwidth(y=y, sr=sr)

    return {
        "duration_sec": round(len(y) / sr, 1),
        "tempo": round(float(tempo[0]), 1),
        "rms_db": round(rms_db, 2),
        "spectral_centroid": round(float(np.mean(sc)), 0),
        "spectral_rolloff": round(float(np.mean(rolloff)), 0),
        "zero_crossing_rate": round(float(np.mean(zcr)), 5),
        "spectral_bandwidth": round(float(np.mean(bw)), 0),
    }


def main():
    rows = []
    errors = []

    fieldnames = ["year", "title", "artist", "filename"] + FEATURE_KEYS

    # 既存CSVがあれば読み込んで途中再開
    done = set()
    if OUTPUT_PATH.exists():
        with open(OUTPUT_PATH, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
                done.add((row["year"], row["title"]))
        print(f"Resuming: {len(done)} tracks already processed")

    for year, songs in sorted(HIT_SONGS.items()):
        print(f"\n=== {year} ===")
        year_dir = DATA_DIR / str(year)
        year_dir.mkdir(exist_ok=True)

        for song in songs:
            key = (str(year), song["title"])
            if key in done:
                print(f"  Skip (done): {song['title']}")
                continue

            print(f"  Downloading: {song['title']} / {song['artist']}...", end=" ", flush=True)
            filepath = download_song(song["title"], song["artist"], year_dir)

            if not filepath:
                print("FAILED (download)")
                errors.append(f"{year}: {song['title']} / {song['artist']} - download failed")
                continue

            print("Analyzing...", end=" ", flush=True)
            try:
                features = analyze_audio(filepath)
            except Exception as e:
                print(f"FAILED (analysis: {e})")
                errors.append(f"{year}: {song['title']} / {song['artist']} - {e}")
                continue

            row = {
                "year": year,
                "title": song["title"],
                "artist": song["artist"],
                "filename": os.path.basename(filepath),
                **features,
            }
            rows.append(row)
            print(f"OK (tempo={features['tempo']}, rms={features['rms_db']}dB)")

            # 1曲ごとにCSV保存（中断対策）
            with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

    print(f"\n--- Done ---")
    print(f"Saved {len(rows)} tracks to {OUTPUT_PATH}")

    if errors:
        print(f"\nErrors ({len(errors)}):")
        for e in errors:
            print(f"  {e}")


if __name__ == "__main__":
    main()
