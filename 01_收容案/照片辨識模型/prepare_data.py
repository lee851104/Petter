"""從農業部「動物認領養」開放資料下載並清理成資料集。

用法：
    python prepare_data.py            # 下載 API、清理、切分，輸出 data/dataset.csv
    python prepare_data.py --offline  # 不重新下載，直接用 data/raw_*.json

輸出欄位：animal_id, shelter_name, split, image_url, kind, coat, age, size, moa_colour
split 依「收容所」切分（同一所只會出現在一個 split），避免高估準確率。
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import urllib.request

from labels import MOA_AGE, MOA_KIND, MOA_SIZE, map_coat

API = "https://data.moa.gov.tw/Service/OpenData/TransService.aspx?UnitId=QcbUEzN6E6DL"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def download():
    os.makedirs(DATA, exist_ok=True)
    for f in glob.glob(os.path.join(DATA, "raw_*.json")):
        os.remove(f)
    skip = 0
    while True:
        url = f"{API}&$top=1000&$skip={skip}"
        with urllib.request.urlopen(url, timeout=60) as r:
            text = r.read().decode("utf-8-sig")
        rows = json.loads(text)
        if not rows:
            break
        with open(os.path.join(DATA, f"raw_{skip}.json"), "w", encoding="utf-8") as f:
            f.write(text)
        print(f"downloaded skip={skip} rows={len(rows)}")
        skip += 1000


def load_raw():
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, "raw_*.json"))):
        text = open(f, encoding="utf-8-sig").read().strip()
        if text.startswith("["):
            rows += json.loads(text)
    return rows


def split_of(shelter: str) -> str:
    # 用收容所名稱雜湊決定 split，結果固定、可重現：約 70% train / 15% val / 15% test
    h = int(hashlib.md5(shelter.encode("utf-8")).hexdigest(), 16) % 100
    return "train" if h < 70 else ("val" if h < 85 else "test")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    if not args.offline:
        download()

    raw = load_raw()
    seen_id, seen_url, out = set(), set(), []
    dropped = {"no_photo": 0, "other_kind": 0, "duplicate": 0}
    for r in raw:
        url = (r.get("album_file") or "").strip()
        kind = MOA_KIND.get(r.get("animal_kind"))
        if not url:
            dropped["no_photo"] += 1
            continue
        if not kind:
            dropped["other_kind"] += 1
            continue
        aid = r.get("animal_id")
        if aid in seen_id or url in seen_url:
            dropped["duplicate"] += 1
            continue
        seen_id.add(aid)
        seen_url.add(url)
        shelter = r.get("shelter_name") or ""
        out.append({
            "animal_id": aid,
            "shelter_name": shelter,
            "split": split_of(shelter),
            "image_url": url,
            "kind": kind,
            "coat": map_coat(kind, r.get("animal_colour")) or "",
            "age": MOA_AGE.get(r.get("animal_age"), ""),
            "size": MOA_SIZE.get(r.get("animal_bodytype"), ""),
            "moa_colour": r.get("animal_colour") or "",
        })

    path = os.path.join(DATA, "dataset.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    print(f"raw={len(raw)} kept={len(out)} dropped={dropped}")
    for s in ("train", "val", "test"):
        part = [o for o in out if o["split"] == s]
        shelters = len({o["shelter_name"] for o in part})
        print(f"  {s}: {len(part)} rows, {shelters} shelters, coat-labelled={sum(1 for o in part if o['coat'])}")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
