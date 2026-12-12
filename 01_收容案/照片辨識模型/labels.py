"""欄位定義與農業部標籤對照表。

模型輸出用英文代碼（方便從 logprobs 算信心分數），前端顯示用中文。
花色對照表是交接文件 §4.3 的初稿，標 None 的代表「先不拿來評估」，
等團隊拍板後直接改這裡即可。
"""

# 模型輸出代碼 -> Demo 表單中文
KIND = {"cat": "貓", "dog": "犬"}
COAT = {
    "orange": "橘",
    "black": "黑",
    "white": "白",
    "tabby": "虎斑",
    "calico": "三花",
    "tuxedo": "黑白",
    "brown": "棕",
    "gray": "灰",
}
AGE = {"young": "幼年", "adult": "成年"}
SIZE = {"small": "小", "medium": "中", "large": "大"}
EAR_TIP = {"clipped": "是", "intact": "否", "hidden": "看不到"}

FIELDS = {"kind": KIND, "coat": COAT, "age": AGE, "size": SIZE, "ear_tip": EAR_TIP}

# ---- 農業部 -> 模型代碼 ----
MOA_KIND = {"狗": "dog", "貓": "cat"}  # 「其他」排除
MOA_AGE = {"CHILD": "young", "ADULT": "adult"}
MOA_SIZE = {"SMALL": "small", "MEDIUM": "medium", "BIG": "large"}

# 花色：不分種類的對照
MOA_COAT_COMMON = {
    "黑色": "black",
    "白色": "white",
    "米色": "white",
    "棕色": "brown",
    "咖啡色": "brown",
    "咖啡棕色": "brown",
    "灰色": "gray",
    "灰白色": "gray",
    "黑灰色": "gray",
    "灰黑色": "gray",
    "棕灰色": "gray",
    "虎斑色": "tabby",
    "虎斑白色": "tabby",
    "黑虎斑色": "tabby",
    "三花色": "calico",
    "黑白色": "tuxedo",
}
# 花色：依種類不同的對照（交接文件 §4.3「黃色」貓犬分開）
MOA_COAT_BY_KIND = {
    "cat": {"黃色": "orange", "黃虎斑色": "orange", "黃白色": "orange"},
    "dog": {"黃色": "brown"},
}
# 未對照（花色、黑黃色、黑棕色、黃白色犬等）→ coat 標籤留空，不計入花色評估


def map_coat(kind: str, colour: str):
    colour = (colour or "").strip()
    if not colour:
        return None
    return MOA_COAT_BY_KIND.get(kind, {}).get(colour) or MOA_COAT_COMMON.get(colour)
