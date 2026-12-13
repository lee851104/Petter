"""用農業部真實資料評估判讀器。

用法：
    # 1) 在驗證集上決定各欄位的信心門檻（答對率 >= 95% 才自動預填），寫入 thresholds.json
    python evaluate.py --split val --n 150 --write-thresholds
    # 2) 在測試集上評估，產出報告 reports/eval_test.md
    python evaluate.py --split test --n 300

判讀結果會存到 results/<split>_<model>.jsonl，重跑時已判讀過的照片不會再呼叫 API（不重複付費）。
"""
import argparse
import csv
import json
import os
import random
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import calibration
from labels import FIELDS
from local_predictors import create_predictor
from predictor import MODEL, PROMPT_VERSION, THRESHOLDS_PATH, load_thresholds, DEFAULT_THRESHOLD

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL_FIELDS = ["kind", "coat", "age", "size"]  # 剪耳沒有真實標籤，不評估
TARGET_ACC = 0.95


def load_rows(split):
    with open(os.path.join(HERE, "data", "dataset.csv"), encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r["split"] == split]


def sample(rows, n, seed=0):
    """依種類分層抽樣，避免全部抽到狗。"""
    rnd = random.Random(seed)
    by_kind = {}
    for r in rows:
        by_kind.setdefault(r["kind"], []).append(r)
    out = []
    for kind, part in by_kind.items():
        k = round(n * len(part) / len(rows))
        out += rnd.sample(part, min(k, len(part)))
    rnd.shuffle(out)
    return out


def macro_f1(pairs, labels):
    f1s = []
    for c in labels:
        tp = sum(1 for y, p in pairs if y == c and p == c)
        fp = sum(1 for y, p in pairs if y != c and p == c)
        fn = sum(1 for y, p in pairs if y == c and p != c)
        if tp + fp + fn == 0:
            continue
        prec = tp / (tp + fp) if tp + fp else 0
        rec = tp / (tp + fn) if tp + fn else 0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0)
    return sum(f1s) / len(f1s) if f1s else 0


def ece(items, bins=10):
    """items: [(confidence, correct)]"""
    total, err = len(items), 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        part = [(c, ok) for c, ok in items if (lo < c <= hi) or (b == 0 and c == 0)]
        if part:
            acc = sum(ok for _, ok in part) / len(part)
            conf = sum(c for c, _ in part) / len(part)
            err += len(part) / total * abs(acc - conf)
    return err


def threshold_for(items, target=TARGET_ACC, min_n=10):
    """找最低的信心門檻，使得信心 >= 門檻的那些題目答對率 >= target。回傳 (門檻, 覆蓋率)。"""
    ranked = sorted(items, key=lambda x: -x[0])
    best = None
    correct = 0
    for i, (c, ok) in enumerate(ranked, 1):
        correct += ok
        if i >= min_n and correct / i >= target:
            # 同分的要一起算，門檻設在這個信心值
            best = (c, i / len(ranked))
    return best if best else (1.01, 0.0)


def run_predictions(rows, out_path, workers, backend="openai"):
    done = {}
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                if d.get("ok"):  # 失敗的下次重試
                    done[d["animal_id"]] = d
    todo = [r for r in rows if r["animal_id"] not in done]
    print(f"{len(done)} cached, {len(todo)} to predict (backend={backend})")
    if not todo:
        return done

    pred = create_predictor(backend)
    # 地端 GPU/CPU 模型避免多執行緒搶同一張卡顯存，預設單執行緒依序推論
    eff_workers = 1 if backend in ("siglip2", "qwenvl") else workers
    lock = threading.Lock()
    cache_dir = os.path.join(HERE, "data", "images")

    def one(r):
        try:
            out = pred.predict_url(r["image_url"], cache_dir=cache_dir)
            return {"animal_id": r["animal_id"], "ok": True, "pred": out}
        except Exception as e:  # 照片抓不到、API 錯誤：記錄下來，不中斷整批
            return {"animal_id": r["animal_id"], "ok": False, "error": f"{type(e).__name__}: {e}"[:300]}

    with open(out_path, "a", encoding="utf-8") as f, ThreadPoolExecutor(eff_workers) as ex:
        futs = [ex.submit(one, r) for r in todo]
        for i, fut in enumerate(as_completed(futs), 1):
            d = fut.result()
            with lock:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                f.flush()
                done[d["animal_id"]] = d
            if i % 20 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)}")
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="openai", choices=["openai", "siglip2", "qwenvl"], help="選擇評估引擎")
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--write-thresholds", action="store_true")
    ap.add_argument("--fit-calibration", action="store_true", help="用這批結果建立 calibration.json（僅 openai 模式使用）")
    args = ap.parse_args()

    rows = sample(load_rows(args.split), args.n)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    tag = f"{MODEL}_{PROMPT_VERSION}" if args.backend == "openai" else f"local_{args.backend}"
    out_path = os.path.join(HERE, "results", f"{args.split}_{tag}.jsonl")
    done = run_predictions(rows, out_path, args.workers, backend=args.backend)

    ok_rows = [(r, done[r["animal_id"]]["pred"]) for r in rows if done.get(r["animal_id"], {}).get("ok")]
    errors = [done[r["animal_id"]]["error"] for r in rows if not done.get(r["animal_id"], {}).get("ok")]

    def raw_of(p, field):
        f = p["fields"][field]
        return f.get("raw_confidence", f["confidence"])

    if args.fit_calibration:
        recs = []
        for r, p in ok_rows:
            kind = p["fields"]["kind"]["code"]
            for field in EVAL_FIELDS:
                if r[field]:
                    recs.append((field, kind, p["fields"][field]["code"], raw_of(p, field), r[field]))
        table = calibration.fit(recs)
        with open(calibration.CALIBRATION_PATH, "w", encoding="utf-8") as f:
            json.dump(table, f, ensure_ascii=False, indent=1)
        print(f"calibration written from {len(ok_rows)} photos: {calibration.CALIBRATION_PATH}")

    if args.backend == "openai":
        cal = calibration.load()
        thresholds = load_thresholds()
        # 每次評估都用「目前的」校正表重算信心，校正表改了不必重新呼叫 API
        for r, p in ok_rows:
            kind = p["fields"]["kind"]["code"]
            for field in EVAL_FIELDS:
                f = p["fields"][field]
                f["raw_confidence"] = raw_of(p, field)
                f["confidence"] = calibration.apply(cal, field, kind, f["code"], f["raw_confidence"])
        model_label = f"`{MODEL}`，提示詞 `{PROMPT_VERSION}`，信心校正：{'有' if cal else '無（原始 logprob）'}"
    else:
        # 地端模型已在推論器內套用驗證集 Temperature Scaling 與專屬 thresholds
        pred_inst = create_predictor(args.backend)
        thresholds = getattr(pred_inst, "thresholds", {})
        model_label = f"`{getattr(pred_inst, 'model', args.backend)}`（地端 LoRA + Temperature Scaling 校準）"

    lines = [f"# 判讀器評估報告：{args.split} 集（{args.backend}）", "",
             f"- 模型：{model_label}",
             f"- 樣本：{len(rows)} 張（成功 {len(ok_rows)}、失敗 {len(errors)}），依收容所切分，這些收容所的照片從未用來調整提示或門檻" if args.split == "test" else f"- 樣本：{len(rows)} 張（成功 {len(ok_rows)}、失敗 {len(errors)}）",
             f"- 種類分布：{dict(Counter(r['kind'] for r, _ in ok_rows))}",
             "", "| 欄位 | 樣本數 | 準確率 | Macro-F1 | 原始 ECE | 校正後 ECE | 95% 準確門檻 | 自動預填率 @95% | 目前門檻下預填率 / 準確率 |",
             "|---|---|---|---|---|---|---|---|---|"]
    new_th = {}
    for field in EVAL_FIELDS:
        items, pairs, raw_items = [], [], []
        for r, p in ok_rows:
            y = r[field]
            if not y:
                continue
            code = p["fields"][field]["code"]
            conf = p["fields"][field]["confidence"]
            pairs.append((y, code))
            items.append((conf, int(code == y)))
            raw_items.append((p["fields"][field]["raw_confidence"], int(code == y)))
        if not items:
            continue
        acc = sum(ok for _, ok in items) / len(items)
        th, cov = threshold_for(items)
        new_th[field] = round(th, 4)
        cur = thresholds.get(field, DEFAULT_THRESHOLD)
        auto = [(c, ok) for c, ok in items if c >= cur]
        auto_txt = f"{len(auto)/len(items):.0%} / {sum(ok for _, ok in auto)/len(auto):.0%}" if auto else "0% / —"
        lines.append(f"| {field} | {len(items)} | {acc:.1%} | {macro_f1(pairs, list(FIELDS[field])):.3f} | "
                     f"{ece(raw_items):.3f} | {ece(items):.3f} | {th if th <= 1 else '達不到'} | {cov:.0%} | {auto_txt} (門檻 {cur}) |")

        # 混淆表
        conf_m = Counter(pairs)
        labs = [l for l in FIELDS[field] if any(l in pr for pr in pairs)]
        lines_cm = [f"", f"<details><summary>{field} 混淆表（列=真實，欄=預測）</summary>", "",
                    "| 真實＼預測 | " + " | ".join(labs) + " |", "|---" * (len(labs) + 1) + "|"]
        for y in labs:
            lines_cm.append(f"| {y} | " + " | ".join(str(conf_m.get((y, p), 0)) for p in labs) + " |")
        lines_cm.append("\n</details>")
        new_th.setdefault("_cm", []).extend(lines_cm)

    cm = new_th.pop("_cm", [])
    lines += cm
    usage = [p["usage"] for _, p in ok_rows if "usage" in p]
    if usage:
        lines += ["", f"- 平均每張 token：輸入 {sum(u['input_tokens'] for u in usage)/len(usage):.0f}、輸出 {sum(u['output_tokens'] for u in usage)/len(usage):.0f}"]
    if errors:
        lines += ["", "## 失敗原因（前 5 筆）", ""] + [f"- {e}" for e in errors[:5]]
    lines += ["", "說明：",
              "- 花色標籤來自 `labels.py` 的對照表；未對照的花色（如「花色」「黑黃色」）不計入。",
              "- 自動預填率 @95%：在答對率 95% 的條件下，有幾成照片的這個欄位可以直接預填。",
              "- ECE 越接近 0，代表信心分數越可信。",
              "- 剪耳（ear_tip）沒有真實標籤，不在評估內，Demo 一律請人確認。"]

    os.makedirs(os.path.join(HERE, "reports"), exist_ok=True)
    suffix = "" if args.backend == "openai" else f"_{args.backend}"
    rpt = os.path.join(HERE, "reports", f"eval_{args.split}{suffix}.md")
    with open(rpt, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:12 + len(EVAL_FIELDS)]))
    print(f"\nreport: {rpt}")

    if args.write_thresholds:
        with open(THRESHOLDS_PATH, "w", encoding="utf-8") as f:
            json.dump(new_th, f, indent=2)
        print(f"thresholds written: {new_th}")


if __name__ == "__main__":
    main()
