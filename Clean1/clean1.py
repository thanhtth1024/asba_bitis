"""
Script làm sạch dataset review từ CSV
CHỈ giữ: review_text, rating
"""

import re
import unicodedata
import pandas as pd

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CẤU HÌNH
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INPUT_FILE = "output.csv"   # <-- file CSV đầu vào
OUTPUT_FILE = "output_clean1.csv"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLEAN TEXT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def clean_text(text):
    if not text or not isinstance(text, str):
        return ""

    # Unicode
    text = unicodedata.normalize("NFC", text)

    # Lowercase
    text = text.lower()

    # ❌ XÓA TEMPLATE SHOPEE (dạng thông tin sản phẩm)
    template_patterns = [
        r"đúng với mô tả.*",
        r"màu sắc.*",
        r"chất liệu.*",
        r"size\s*\d+",
    ]
    for pattern in template_patterns:
        text = re.sub(pattern, "", text)

    # 🔧 THAY ":" → khoảng trắng (tránh dính chữ)
    text = text.replace(":", " ")

    # Xóa URL
    text = re.sub(r"http\S+|www\S+", "", text)

    # Xóa HTML
    text = re.sub(r"<.*?>", "", text)

    # Xóa ký tự đặc biệt (giữ tiếng Việt)
    text = re.sub(r"[^\w\s\u00C0-\u024F\u1E00-\u1EFF]", " ", text)

    # Chuẩn hóa khoảng trắng
    text = re.sub(r"\s+", " ", text).strip()

    return text


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MAIN
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def main():
    print("🚀 Start cleaning CSV...")

    # Đọc CSV
    df = pd.read_csv(INPUT_FILE)

    print("📌 Columns ban đầu:", list(df.columns))

    # ⚠️ Đảm bảo đúng tên cột
    # Nếu CSV là: comment → đổi thành review_text
    if "comment" in df.columns:
        df.rename(columns={"comment": "review_text"}, inplace=True)

    # Nếu đã là review_text thì giữ nguyên

    # Chỉ giữ 2 cột
    df = df[["review_text", "rating"]].copy()

    total_raw = len(df)

    # ── Xóa rating lỗi ──
    df = df[df["rating"].notna() & (df["rating"] > 0)]

    # ── Xử lý text ──
    df["review_text"] = df["review_text"].fillna("").astype(str)

    # Xóa rỗng
    df = df[df["review_text"].str.strip() != ""]

    # Clean text
    df["review_text"] = df["review_text"].apply(clean_text)

    # Xóa rỗng sau clean
    df = df[df["review_text"].str.strip() != ""]

    # Xóa duplicate
    before = len(df)
    df = df.drop_duplicates(subset=["review_text"])
    removed_dup = before - len(df)

    # ── Save ──
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    # ── Report ──
    print("\n📊 REPORT")
    print("Tổng ban đầu:", total_raw)
    print("Sau clean:", len(df))
    print("Xóa duplicate:", removed_dup)

    print("\n⭐ Rating distribution:")
    for i in range(5, 0, -1):
        print(f"{i}★:", (df["rating"] == i).sum())

    print("\n💾 Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()