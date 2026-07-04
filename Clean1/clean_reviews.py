"""
Script làm sạch dataset review giày Biti's Hunter từ Shopee.
CHỈ giữ lại: review_text, rating
Sử dụng: pandas, re, unicodedata, json
"""

import json
import re
import unicodedata
import pandas as pd

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CẤU HÌNH
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INPUT_FILE = "shopee_reviews_1775238651807.json"
OUTPUT_FILE = "cleaned_reviews.csv"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BƯỚC 1 — ĐỌC FILE & CHỈ GIỮ 2 CỘT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def step1_load(input_file):
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)
    total_raw = len(df)

    # Chỉ giữ comment + rating
    df = df[["comment", "rating"]].copy()

    # Đổi tên
    df.rename(columns={"comment": "review_text"}, inplace=True)

    print(f"✅ Load: {total_raw} dòng")
    return df, total_raw


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BƯỚC 2 — XỬ LÝ MISSING + XÓA RỖNG
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def step2_clean_basic(df):
    before = len(df)

    # Xóa dòng không có rating
    df = df[df["rating"].notna() & (df["rating"] > 0)].copy()

    # Chuẩn hóa text
    df["review_text"] = df["review_text"].fillna("").astype(str)

    # Xóa comment rỗng
    df = df[df["review_text"].str.strip() != ""].copy()

    print(f"✅ Clean basic: còn {len(df)} dòng (xóa {before - len(df)})")
    return df


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BƯỚC 3 — CHUẨN HÓA TEXT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def clean_text(text):
    if not text:
        return ""

    # Unicode
    text = unicodedata.normalize("NFC", text)

    # Lowercase
    text = text.lower()

    # Xóa URL
    text = re.sub(r"http\S+|www\S+", "", text)

    # Xóa HTML
    text = re.sub(r"<.*?>", "", text)

    # Xóa ký tự đặc biệt (giữ tiếng Việt)
    text = re.sub(r"[^\w\s\u00C0-\u024F\u1E00-\u1EFF]", "", text)

    # Chuẩn hóa khoảng trắng
    text = re.sub(r"\s+", " ", text).strip()

    return text


def step3_normalize(df):
    df["review_text"] = df["review_text"].apply(clean_text)

    # Xóa dòng bị rỗng sau clean
    df = df[df["review_text"].str.strip() != ""].copy()

    print(f"✅ Normalize text: còn {len(df)} dòng")
    return df


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BƯỚC 4 — XỬ LÝ TEENCODE + DUPLICATE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEENCODE_DICT = {
    "ko": "không",
    "kh": "không",
    "k": "không",
    "đc": "được",
    "dc": "được",
    "sp": "sản phẩm",
    "ok": "okay",
    "sz": "size",
    "mk": "mình",
    "mik": "mình",
}


def replace_teencode(text):
    for k, v in TEENCODE_DICT.items():
        text = re.sub(r"\b" + re.escape(k) + r"\b", v, text)
    return text


def step4_teencode_duplicate(df):
    df["review_text"] = df["review_text"].apply(replace_teencode)

    before = len(df)
    df = df.drop_duplicates(subset=["review_text"])

    print(f"✅ Remove duplicate: xóa {before - len(df)} dòng")
    return df


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BƯỚC 5 — EXPORT + THỐNG KÊ
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def step5_export(df, total_raw):
    print("\n📊 THỐNG KÊ")
    print(f"Tổng ban đầu: {total_raw}")
    print(f"Sau xử lý: {len(df)}")

    print("\n⭐ Rating distribution:")
    for i in range(5, 0, -1):
        print(f"{i}★: {(df['rating'] == i).sum()}")

    # Export
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print(f"\n💾 Saved: {OUTPUT_FILE}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MAIN
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def main():
    print("🚀 Start cleaning...")

    df, total_raw = step1_load(INPUT_FILE)
    df = step2_clean_basic(df)
    df = step3_normalize(df)
    df = step4_teencode_duplicate(df)
    step5_export(df, total_raw)


if __name__ == "__main__":
    main()