"""Billboard Year-End Hot 100 Top 5をWikipediaからスクレイピングし、
hit_songs.py と data/billboard_top5.json を生成する。
"""

import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

YEARS = range(2000, 2025)
TOP_N = 5
JSON_PATH = Path("data/billboard_top5.json")
PY_PATH = Path("hit_songs.py")

headers = {"User-Agent": "Mozilla/5.0 (research bot; music trend analysis)"}


def scrape():
    result = {}
    for year in YEARS:
        url = f"https://en.wikipedia.org/wiki/Billboard_Year-End_Hot_100_singles_of_{year}"
        r = requests.get(url, headers=headers)
        if r.status_code != 200:
            print(f"{year}: HTTP {r.status_code}")
            continue
        soup = BeautifulSoup(r.text, "html.parser")
        tables = soup.find_all("table", class_="wikitable")
        if not tables:
            print(f"{year}: No table found")
            continue

        rows = tables[0].find_all("tr")[1:TOP_N + 1]
        songs = []
        last_artist = ""
        for row in rows:
            cells = row.find_all("td")
            title = cells[1].get_text(strip=True).strip('"')
            if len(cells) >= 3:
                last_artist = cells[2].get_text(strip=True)
            songs.append({"title": title, "artist": last_artist})

        # "featuring" 等の前後にスペースを入れる
        for s in songs:
            s["artist"] = re.sub(r"featuring", " featuring ", s["artist"])
            s["artist"] = re.sub(r"(\w)and(\w)", r"\1 and \2", s["artist"])
            s["artist"] = re.sub(r"  +", " ", s["artist"]).strip()

        result[year] = songs
        print(f"{year}: {songs[0]['title']} / {songs[0]['artist']}")
        time.sleep(0.3)

    return result


def save_json(data):
    JSON_PATH.parent.mkdir(exist_ok=True)
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved: {JSON_PATH}")


def save_hit_songs_py(data):
    lines = [
        '"""Billboard Year-End Hot 100 Top 5 (2000-2024)',
        "",
        "Source: Wikipedia - Billboard Year-End Hot 100",
        '"""',
        "",
        "HIT_SONGS = {",
    ]
    for year in sorted(data.keys(), key=lambda x: int(x)):
        songs = data[year]
        lines.append(f"    {year}: [")
        for s in songs:
            t = s["title"].replace('"', '\\"')
            a = s["artist"].replace('"', '\\"')
            lines.append(f'        {{"title": "{t}", "artist": "{a}"}},')
        lines.append("    ],")
    lines.append("}")
    lines.append("")

    with open(PY_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved: {PY_PATH}")


def main():
    data = scrape()
    save_json(data)
    save_hit_songs_py(data)


if __name__ == "__main__":
    main()
