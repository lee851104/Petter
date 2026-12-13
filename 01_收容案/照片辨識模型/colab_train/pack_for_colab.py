"""在本機（台灣 IP）先下載並壓縮農業部照片成單一輕量 ZIP，徹底避開 Google Colab 海外 IP 連不上 `.gov.tw` 的 Timeout 問題。

產出檔案：`colab_train/colab_dataset_bundle.zip`（約 120~140 MB，含 dataset.csv 與 512x512 RGB JPG）
用法：
    uv run --with pillow python colab_train/pack_for_colab.py
    （若已安裝 Pillow：python colab_train/pack_for_colab.py）
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import random
import ssl
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
DATA_DIR = os.path.join(ROOT_DIR, "data")
CACHE_IMG_DIR = os.path.join(DATA_DIR, "images")
CSV_PATH = os.path.join(DATA_DIR, "dataset.csv")
DEFAULT_OUT = os.path.join(THIS_DIR, "colab_dataset_bundle.zip")

# pet.gov.tw 憑證相容處理
SSL_CTX = ssl.create_default_context()
SSL_CTX.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)


def stratified_sample(rows: list[dict], n: int, seed: int = 0) -> list[dict]:
    if n <= 0 or len(rows) <= n:
        return list(rows)
    rnd = random.Random(seed)
    by_kind: dict[str, list[dict]] = {}
    for r in rows:
        by_kind.setdefault(r["kind"], []).append(r)
    out = []
    for part in by_kind.values():
        k = round(n * len(part) / len(rows))
        out.extend(rnd.sample(part, min(k, len(part))))
    rnd.shuffle(out)
    return out


def fetch_and_compress_jpeg(row: dict, max_side: int = 512, quality: int = 88) -> tuple[str, bytes | None]:
    aid = row["animal_id"]
    url = row["image_url"]
    raw_bytes = None

    # 1. 優先讀本機已快取的原圖
    base_name = os.path.basename(url.split("?")[0])
    local_cache = os.path.join(CACHE_IMG_DIR, base_name)
    if os.path.exists(local_cache) and os.path.getsize(local_cache) > 256:
        try:
            with open(local_cache, "rb") as f:
                raw_bytes = f.read()
        except OSError:
            raw_bytes = None

    # 2. 未快取則用台灣本機網路下載（失敗自動重試 2 次）
    if raw_bytes is None:
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "petter-colab-packer/1.0"})
                with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as resp:
                    raw_bytes = resp.read()
                break
            except Exception:
                if attempt == 0:
                    time.sleep(0.4)

    if not raw_bytes:
        return aid, None

    try:
        img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        return aid, buf.getvalue()
    except Exception:
        return aid, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-train", type=int, default=3500, help="訓練集打包張數上限（預設 3500，設 0 代表全量）")
    ap.add_argument("--max-side", type=int, default=512, help="圖片最長邊像素（預設 512，兼顧 SigLIP2 384 與 Qwen 448）")
    ap.add_argument("--workers", type=int, default=24, help="平行下載執行緒數")
    ap.add_argument("--out", default=DEFAULT_OUT, help="輸出 zip 路徑")
    args = ap.parse_args()

    if not os.path.exists(CSV_PATH):
        print("找不到 data/dataset.csv，先執行 prepare_data.py 下載清單...")
        sys.path.insert(0, ROOT_DIR)
        import prepare_data
        prepare_data.main()

    with open(CSV_PATH, encoding="utf-8-sig") as f:
        all_rows = list(csv.DictReader(f))

    train_rows = stratified_sample([r for r in all_rows if r["split"] == "train"], args.max_train, seed=0)
    val_rows = [r for r in all_rows if r["split"] == "val"]
    test_rows = [r for r in all_rows if r["split"] == "test"]
    selected = train_rows + val_rows + test_rows

    print(
        f"準備打包共 {len(selected)} 張照片 "
        f"(train={len(train_rows)}, val={len(val_rows)}, test={len(test_rows)}) -> {args.out}"
    )

    t0 = time.time()
    ok_count, fail_count = 0, 0
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    # 使用 ZIP_STORED 寫入已壓縮的 JPEG，打包速度最快
    with zipfile.ZipFile(args.out, "w", compression=zipfile.ZIP_STORED) as zf:
        # 完整 dataset.csv 一併放進壓縮包，確保抽樣 seed=0 與本機 eval_test.md 100% 對齊
        zf.write(CSV_PATH, "dataset.csv", compress_type=zipfile.ZIP_DEFLATED)

        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(fetch_and_compress_jpeg, r, args.max_side) for r in selected]
            for idx, fut in enumerate(as_completed(futs), 1):
                aid, jpg_bytes = fut.result()
                if jpg_bytes:
                    zf.writestr(f"images/{aid}.jpg", jpg_bytes)
                    ok_count += 1
                else:
                    fail_count += 1
                if idx % 250 == 0 or idx == len(selected):
                    elapsed = time.time() - t0
                    print(f"  進度 {idx}/{len(selected)} | 成功 {ok_count} | 失敗/失效網址 {fail_count} | 耗時 {elapsed:.1f}s")

    size_mb = os.path.getsize(args.out) / (1024 * 1024)
    print(f"\n打包完成！檔案：{args.out}（{size_mb:.1f} MB，共 {ok_count} 張有效照片）")
    print("請將此 zip 上傳至你的 Google 雲端硬碟根目錄（MyDrive/colab_dataset_bundle.zip），Colab 即可 3 秒掛載解壓開訓！")


if __name__ == "__main__":
    main()
