"""Audio Features可視化スクリプト"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path

matplotlib.rcParams["font.family"] = "Hiragino Sans"

DATA_PATH = Path("data/audio_features.csv")
IMG_DIR = Path("docs/images")


def plot_metric(df, yearly_avg, key, meta, output_path):
    """個別指標のグラフを1枚のPNGとして出力"""
    fig, ax = plt.subplots(figsize=(14, 4))

    ax.scatter(df["year"], df[key], alpha=0.35, s=30, color="steelblue",
               label="Individual tracks", zorder=2)
    ax.plot(yearly_avg.index, yearly_avg[key], color="crimson",
            linewidth=2, marker="o", markersize=5, label="Yearly average", zorder=3)

    ax.set_ylabel(meta["label"], fontsize=11)
    ax.set_title(f"{meta['label']} — {meta['desc']}", fontsize=13)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_xticks(range(2000, 2025))
    ax.tick_params(axis="x", rotation=45)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {output_path}")


def main():
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} tracks from {DATA_PATH}")

    IMG_DIR.mkdir(parents=True, exist_ok=True)

    metrics = {
        "rms_db": {"label": "RMS Loudness (dB)", "desc": "音圧（高い=大きい）"},
        "spectral_centroid": {"label": "Spectral Centroid (Hz)", "desc": "音の明るさ（高い=HiFi寄り、低い=LoFi寄り）"},
        "spectral_rolloff": {"label": "Spectral Rolloff (Hz)", "desc": "エネルギー上限周波数"},
        "spectral_bandwidth": {"label": "Spectral Bandwidth (Hz)", "desc": "周波数の広がり（広い=HiFi、狭い=LoFi）"},
        "tempo": {"label": "Tempo (BPM)", "desc": "テンポ"},
        "zero_crossing_rate": {"label": "Zero Crossing Rate", "desc": "ノイズ感・パーカッシブさ"},
    }

    yearly_avg = df.groupby("year")[list(metrics.keys())].mean()

    # 個別グラフ
    for key, meta in metrics.items():
        out = IMG_DIR / f"{key}.png"
        plot_metric(df, yearly_avg, key, meta, out)

    # 統合グラフも引き続き生成
    fig, axes = plt.subplots(len(metrics), 1, figsize=(14, 4 * len(metrics)),
                             sharex=True)
    fig.suptitle("Billboard Hot 100 Top 5 — Audio Feature Trends (2000-2024)",
                 fontsize=16, fontweight="bold", y=0.995)

    for ax, (key, meta) in zip(axes, metrics.items()):
        ax.scatter(df["year"], df[key], alpha=0.35, s=30, color="steelblue",
                   label="Individual tracks", zorder=2)
        ax.plot(yearly_avg.index, yearly_avg[key], color="crimson",
                linewidth=2, marker="o", markersize=5, label="Yearly average", zorder=3)
        ax.set_ylabel(meta["label"], fontsize=11)
        ax.set_title(f"{meta['label']} — {meta['desc']}", fontsize=12)
        ax.legend(loc="upper right", fontsize=9)
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Year", fontsize=12)
    axes[-1].set_xticks(range(2000, 2025))
    axes[-1].tick_params(axis="x", rotation=45)

    plt.tight_layout()
    out = IMG_DIR / "music_trends_all.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print(f"  Saved: {out}")
    plt.close()


if __name__ == "__main__":
    main()
