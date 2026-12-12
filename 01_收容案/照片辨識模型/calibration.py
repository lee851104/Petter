"""信心校正：把模型的原始機率換成「在真實資料上實際答對的比例」。

GPT 的 logprobs 幾乎都是 99% 以上，答錯時也一樣，不能直接拿來判斷要不要請人確認。
所以改用經驗值：在校正集上統計
    （欄位, 種類, 模型給的答案, 原始機率高或低）
這組情況下，模型實際答對幾成，就當作信心分數。
例如「狗 / 花色 / 判成 black」實際答對 95% → 信心 0.95；
「狗 / 花色 / 判成 brown」只答對 60% → 信心 0.60 → 請人確認。

樣本少的格子用 Beta 平滑往上一層（同欄位同種類的整體答對率）靠攏，避免 3 張全對就變成 100%。
"""
import json
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CALIBRATION_PATH = os.path.join(HERE, "calibration.json")
RAW_HIGH = 0.99  # 原始機率 >= 這個值算「高」
PRIOR_WEIGHT = 8  # 平滑強度：相當於先假設有 8 張照片是上一層的答對率


def bucket(field, kind, code, raw):
    return f"{field}|{kind}|{code}|{'hi' if raw >= RAW_HIGH else 'lo'}"


def fit(records):
    """records: [(field, kind, code, raw_confidence, truth)] -> 校正表 dict"""
    cell = defaultdict(lambda: [0, 0])  # bucket -> [correct, n]
    parent = defaultdict(lambda: [0, 0])  # field|kind -> [correct, n]
    top = defaultdict(lambda: [0, 0])  # field -> [correct, n]
    confusion = defaultdict(lambda: defaultdict(int))  # field|kind|code -> {truth: n}
    for field, kind, code, raw, truth in records:
        ok = int(code == truth)
        confusion[f"{field}|{kind}|{code}"][truth] += 1
        for d, k in ((cell, bucket(field, kind, code, raw)), (parent, f"{field}|{kind}"), (top, field)):
            d[k][0] += ok
            d[k][1] += 1

    def smooth(c, n, prior):
        return (c + PRIOR_WEIGHT * prior) / (n + PRIOR_WEIGHT)

    table = {"_field": {}, "_parent": {}, "cells": {}}
    for f, (c, n) in top.items():
        table["_field"][f] = {"acc": round(smooth(c, n, 0.5), 4), "n": n}
    for k, (c, n) in parent.items():
        f = k.split("|")[0]
        table["_parent"][k] = {"acc": round(smooth(c, n, table["_field"][f]["acc"]), 4), "n": n}
    for k, (c, n) in cell.items():
        f, kind = k.split("|")[:2]
        table["cells"][k] = {"acc": round(smooth(c, n, table["_parent"][f"{f}|{kind}"]["acc"]), 4), "n": n}
    # 模型說 X 的時候，真實答案的分布：用來產生「請確認」時的候選選項
    table["confusion"] = {k: dict(v) for k, v in confusion.items()}
    return table


def alternatives(table, field, kind, code, raw_probs, k=3):
    """請人確認時列出的候選：模型的答案優先，再補「模型說 X 時實際常見的答案」，最後用原始機率排序。"""
    scores = {c: p * 0.01 for c, p in raw_probs.items()}  # 原始機率只當同分時的排序依據
    scores[code] = scores.get(code, 0) + 10
    if table:
        dist = table.get("confusion", {}).get(f"{field}|{kind}|{code}", {})
        n = sum(dist.values())
        for truth, cnt in dist.items():
            if truth != code and truth in scores:
                scores[truth] += cnt / n
    total = sum(scores.values())
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])[:k]
    return [(c, round(s / total, 4)) for c, s in ranked]


def load():
    if os.path.exists(CALIBRATION_PATH):
        with open(CALIBRATION_PATH, encoding="utf-8") as f:
            return json.load(f)
    return None


def apply(table, field, kind, code, raw):
    """回傳校正後信心；沒有校正表時回傳原始機率。"""
    if not table:
        return raw
    c = table["cells"].get(bucket(field, kind, code, raw))
    if c:
        return c["acc"]
    p = table["_parent"].get(f"{field}|{kind}")
    if p:
        # 沒看過的答案：用上一層答對率再打折，傾向請人確認
        return round(p["acc"] * 0.8, 4)
    return raw
