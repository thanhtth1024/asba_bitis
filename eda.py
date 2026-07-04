# ==========================================
# EDA CHO DATASET ABSA (review, aspect, sentiment)
# ==========================================

from pathlib import Path
from collections import Counter
import re
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from wordcloud import STOPWORDS, WordCloud

try:
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# ==========================================
# 1. CẤU HÌNH
# ==========================================
INPUT_FILE = "absa_output.csv"
OUTPUT_DIR = Path("eda_output") / "results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")


def normalize_sentiment(sentiment_raw: str) -> str:
    """Chuẩn hóa sentiment về 3 nhóm: positive / negative / neutral."""
    text = str(sentiment_raw).strip().lower()

    if any(token in text for token in ["positive", "pos", "tich", "tot", "hai long", "5", "4"]):
        return "positive"
    if any(token in text for token in ["negative", "neg", "tieu", "te", "that vong", "1", "2"]):
        return "negative"
    return "neutral"


def clean_tokens(text: str, extra_stopwords: set) -> list[str]:
    words = re.findall(r"\w+", text.lower())
    return [w for w in words if len(w) >= 2 and w not in extra_stopwords and not w.isdigit()]


def extract_top_keywords(text_series: pd.Series, extra_stopwords: set, top_n: int = 20) -> list[tuple[str, int]]:
    all_words = []
    for text in text_series.fillna("").astype(str):
        all_words.extend(clean_tokens(text, extra_stopwords))
    return Counter(all_words).most_common(top_n)


def extract_top_phrases(
    text_series: pd.Series,
    extra_stopwords: set,
    ngram_range: tuple[int, int] = (2, 2),
    top_n: int = 80,
    min_freq: int = 5,
) -> list[tuple[str, int]]:
    """Trích xuất cụm từ phổ biến (ưu tiên bi-gram) và giảm nhiễu cụm từ vô nghĩa."""
    n_min, n_max = ngram_range
    phrase_counter = Counter()
    phrase_token_stopwords = {
        "không",
        "có",
        "này",
        "kia",
        "rất",
        "hơi",
        "và",
        "nhưng",
        "thì",
        "là",
        "cũng",
        "đã",
        "cho",
        "với",
        "được",
        "bị",
        "mình",
        "shop",
    }

    for text in text_series.fillna("").astype(str):
        tokens = clean_tokens(text, extra_stopwords)
        if len(tokens) < n_min:
            continue
        for n in range(n_min, n_max + 1):
            if len(tokens) < n:
                continue
            for i in range(len(tokens) - n + 1):
                phrase_tokens = tokens[i : i + n]
                if any(token in phrase_token_stopwords for token in phrase_tokens):
                    continue
                if len(set(phrase_tokens)) < len(phrase_tokens):
                    continue
                phrase_counter[" ".join(phrase_tokens)] += 1

    # Lọc cụm xuất hiện quá ít và giảm trùng lặp ngữ nghĩa.
    filtered_phrases = [(phrase, freq) for phrase, freq in phrase_counter.items() if freq >= min_freq]
    filtered_phrases.sort(key=lambda x: x[1], reverse=True)

    selected_phrases = []
    for phrase, freq in filtered_phrases:
        token_set = set(phrase.split())
        is_redundant = False
        for kept_phrase, _ in selected_phrases:
            kept_token_set = set(kept_phrase.split())
            if token_set == kept_token_set:
                is_redundant = True
                break
            overlap_ratio = len(token_set & kept_token_set) / max(len(token_set | kept_token_set), 1)
            if overlap_ratio >= 0.8:
                is_redundant = True
                break
        if not is_redundant:
            selected_phrases.append((phrase, freq))
        if len(selected_phrases) >= top_n:
            break

    return selected_phrases


def save_fig(fig_name: str) -> None:
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / fig_name, dpi=300, bbox_inches="tight")
    plt.show()


def save_plotly_fig(fig, file_name: str) -> None:
    fig.write_html(OUTPUT_DIR / file_name, include_plotlyjs="cdn", full_html=True)


# ==========================================
# 2. LOAD DATA
# ==========================================
df = pd.read_csv(INPUT_FILE)

print("===== DATA OVERVIEW =====")
print(df.head())
print(df.info())
print(df.isnull().sum())
print("Shape:", df.shape)

# Chuẩn hóa dữ liệu đầu vào.
df["review"] = df["review"].astype(str)
df["aspect"] = df["aspect"].astype(str)
df["sentiment_norm"] = df["sentiment"].apply(normalize_sentiment)


# ==========================================
# 3. FEATURE ENGINEERING (ĐỘ DÀI REVIEW)
# ==========================================
df["char_len"] = df["review"].apply(len)
df["word_count"] = df["review"].apply(lambda x: len(x.split()))

print("\n===== LENGTH STATS =====")
print(df[["char_len", "word_count"]].describe())


# ==========================================
# 4. PHÂN BỐ ĐỘ DÀI REVIEW
# ==========================================
plt.figure(figsize=(10, 5))
sns.histplot(df["word_count"], bins=40, kde=True, color="#1f77b4")
plt.title("Phân bố số lượng từ trong review")
plt.xlabel("Word count")
plt.ylabel("Frequency")
save_fig("length_distribution.png")


# ==========================================
# 5. PHÂN BỐ SENTIMENT + NSS TỔNG THỂ
# ==========================================
sentiment_order = ["positive", "neutral", "negative"]
sentiment_counts = (
    df["sentiment_norm"]
    .value_counts()
    .reindex(sentiment_order, fill_value=0)
    .reset_index()
)
sentiment_counts.columns = ["sentiment", "count"]

total_reviews = len(df)
positive_count = int((df["sentiment_norm"] == "positive").sum())
negative_count = int((df["sentiment_norm"] == "negative").sum())
nss = ((positive_count - negative_count) / total_reviews) * 100 if total_reviews else 0.0

print("\n===== NET SENTIMENT SCORE (NSS) =====")
print(f"Positive: {positive_count}")
print(f"Negative: {negative_count}")
print(f"Total   : {total_reviews}")
print(f"NSS     : {nss:.2f}%")

plt.figure(figsize=(8, 5))
ax = sns.barplot(
    data=sentiment_counts,
    x="sentiment",
    y="count",
    hue="sentiment",
    palette=["#2ca02c", "#9e9e9e", "#d62728"],
    legend=False,
)
plt.title(f"Phân bố sentiment (NSS = {nss:.2f}%)")
plt.xlabel("Sentiment")
plt.ylabel("Số lượng")
for p in ax.patches:
    height = p.get_height()
    ax.text(p.get_x() + p.get_width() / 2.0, height, f"{int(height)}", ha="center", va="bottom", fontsize=11)
save_fig("sentiment_distribution_with_nss.png")


# ==========================================
# 6. PHÂN BỐ ASPECT + NSS THEO ASPECT
# ==========================================
plt.figure(figsize=(11, 6))
sns.countplot(data=df, y="aspect", order=df["aspect"].value_counts().index, color="#4c78a8")
plt.title("Phân bố Aspect")
plt.xlabel("Số lượng")
plt.ylabel("Aspect")
save_fig("aspect_distribution.png")

aspect_nss = (
    df.groupby("aspect")
    .agg(
        total_reviews=("review", "size"),
        positive=("sentiment_norm", lambda x: (x == "positive").sum()),
        negative=("sentiment_norm", lambda x: (x == "negative").sum()),
    )
    .reset_index()
)
aspect_nss["nss"] = ((aspect_nss["positive"] - aspect_nss["negative"]) / aspect_nss["total_reviews"]) * 100
aspect_nss = aspect_nss.sort_values("nss", ascending=True)

print("\n===== NSS THEO ASPECT =====")
print(aspect_nss)

plt.figure(figsize=(11, 6))
palette = ["#d62728" if value < 0 else "#2ca02c" for value in aspect_nss["nss"]]
sns.barplot(data=aspect_nss, y="aspect", x="nss", hue="aspect", palette=palette, legend=False)
plt.axvline(0, color="black", linewidth=1)
plt.title("NSS theo Aspect")
plt.xlabel("NSS (%)")
plt.ylabel("Aspect")
save_fig("aspect_nss.png")


# ==========================================
# 7. WORDCLOUD THEO NHÓM TÍCH CỰC / TIÊU CỰC
# ==========================================
custom_stopwords = {
    "shop",
    "sản",
    "phẩm",
    "san",
    "pham",
    "được",
    "duoc",
    "và",
    "voi",
    "mình",
    "minh",
    "này",
    "nay",
}
all_stopwords = set(STOPWORDS).union(custom_stopwords)

sentiment_groups = [
    ("positive", "WordCloud cụm từ - Lý do KH khen ngợi", "YlGn"),
    ("negative", "WordCloud cụm từ - Lý do KH phàn nàn", "OrRd"),
]

keyword_rows = []
for label, title, cmap in sentiment_groups:
    reviews_by_label = df[df["sentiment_norm"] == label]["review"]
    top_phrases = extract_top_phrases(reviews_by_label, all_stopwords, ngram_range=(2, 2), top_n=120, min_freq=5)

    if top_phrases:
        phrase_freq = dict(top_phrases)
        wc = WordCloud(
            width=1100,
            height=500,
            background_color="white",
            colormap=cmap,
            collocations=False,
        ).generate_from_frequencies(phrase_freq)

        plt.figure(figsize=(12, 5))
        plt.imshow(wc, interpolation="bilinear")
        plt.axis("off")
        plt.title(title)
        save_fig(f"wordcloud_{label}.png")

    top_keywords = extract_top_keywords(reviews_by_label, all_stopwords, top_n=20)
    for phrase, freq in top_phrases[:30]:
        keyword_rows.append({"sentiment_group": label, "feature_type": "phrase", "keyword": phrase, "frequency": freq})
    for word, freq in top_keywords:
        keyword_rows.append({"sentiment_group": label, "feature_type": "word", "keyword": word, "frequency": freq})

keyword_df = pd.DataFrame(keyword_rows)

print("\n===== TOP KEYWORDS THEO NHÓM CẢM XÚC =====")
for label in ["positive", "negative"]:
    print(f"\n[{label.upper()}]")
    subset = keyword_df[
        (keyword_df["sentiment_group"] == label)
        & (keyword_df["feature_type"] == "phrase")
    ].head(10)
    for _, row in subset.iterrows():
        print(f"{row['keyword']}: {row['frequency']}")


# ==========================================
# 8. ASPECT vs SENTIMENT HEATMAP
# ==========================================
pivot = pd.crosstab(df["aspect"], df["sentiment_norm"])

print("\n===== ASPECT vs SENTIMENT =====")
print(pivot)

plt.figure(figsize=(11, 6))
sns.heatmap(pivot, annot=True, fmt="d", cmap="Blues")
plt.title("Aspect vs Sentiment")
save_fig("aspect_vs_sentiment_heatmap.png")


# ==========================================
# 8.5. PER-ASPECT EDA
# ==========================================
print("\n===== PER-ASPECT DETAILED ANALYSIS =====")

unique_aspects = df["aspect"].unique()
per_aspect_data = []

for aspect in sorted(unique_aspects):
    aspect_df = df[df["aspect"] == aspect]
    aspect_size = len(aspect_df)
    
    print(f"\n[{aspect.upper()}] - {aspect_size} reviews")
    
    # Sentiment distribution for this aspect
    aspect_sentiment = aspect_df["sentiment_norm"].value_counts().reindex(sentiment_order, fill_value=0)
    aspect_pos = int((aspect_df["sentiment_norm"] == "positive").sum())
    aspect_neg = int((aspect_df["sentiment_norm"] == "negative").sum())
    aspect_nss_val = ((aspect_pos - aspect_neg) / aspect_size * 100) if aspect_size > 0 else 0
    
    print(f"  Positive: {aspect_pos}, Negative: {aspect_neg}, NSS: {aspect_nss_val:.2f}%")
    
    # Length statistics
    char_mean = aspect_df["char_len"].mean()
    word_mean = aspect_df["word_count"].mean()
    print(f"  Avg chars: {char_mean:.1f}, Avg words: {word_mean:.1f}")
    
    per_aspect_data.append({
        "aspect": aspect,
        "total_reviews": aspect_size,
        "positive": aspect_pos,
        "negative": aspect_neg,
        "neutral": aspect_sentiment["neutral"],
        "nss": round(aspect_nss_val, 2),
        "avg_char_len": round(char_mean, 1),
        "avg_word_count": round(word_mean, 1)
    })
    
    # Sentiment bar chart for this aspect
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    sentiment_data = pd.DataFrame({
        "sentiment": sentiment_order,
        "count": [aspect_sentiment[s] for s in sentiment_order]
    })
    sns.barplot(data=sentiment_data, x="sentiment", y="count", 
                palette=["#2ca02c", "#9e9e9e", "#d62728"], ax=ax1)
    ax1.set_title(f"Sentiment Distribution - {aspect} (NSS: {aspect_nss_val:.2f}%)")
    ax1.set_ylabel("Count")
    for p in ax1.patches:
        height = p.get_height()
        ax1.text(p.get_x() + p.get_width() / 2.0, height, f"{int(height)}", 
                ha="center", va="bottom", fontsize=10)
    
    # Length distribution
    sns.histplot(aspect_df["word_count"], bins=30, kde=True, color="#1f77b4", ax=ax2)
    ax2.set_title(f"Word Count Distribution - {aspect}")
    ax2.set_xlabel("Word count")
    ax2.set_ylabel("Frequency")
    
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"aspect_detail_{aspect.replace(' ', '_').lower()}.png", dpi=300, bbox_inches="tight")
    plt.close()
    
    # WordCloud for positive reviews of this aspect
    positive_reviews = aspect_df[aspect_df["sentiment_norm"] == "positive"]["review"]
    if len(positive_reviews) > 0:
        top_phrases_pos = extract_top_phrases(positive_reviews, all_stopwords, ngram_range=(2, 2), top_n=100, min_freq=2)
        if top_phrases_pos:
            phrase_freq_pos = dict(top_phrases_pos)
            wc_pos = WordCloud(width=1000, height=500, background_color="white", 
                              colormap="Greens", collocations=False).generate_from_frequencies(phrase_freq_pos)
            plt.figure(figsize=(12, 5))
            plt.imshow(wc_pos, interpolation="bilinear")
            plt.axis("off")
            plt.title(f"Positive phrases - {aspect}")
            plt.tight_layout()
            plt.savefig(OUTPUT_DIR / f"wordcloud_{aspect.replace(' ', '_').lower()}_positive.png", dpi=300, bbox_inches="tight")
            plt.close()
    
    # WordCloud for negative reviews of this aspect
    negative_reviews = aspect_df[aspect_df["sentiment_norm"] == "negative"]["review"]
    if len(negative_reviews) > 0:
        top_phrases_neg = extract_top_phrases(negative_reviews, all_stopwords, ngram_range=(2, 2), top_n=100, min_freq=2)
        if top_phrases_neg:
            phrase_freq_neg = dict(top_phrases_neg)
            wc_neg = WordCloud(width=1000, height=500, background_color="white", 
                              colormap="Reds", collocations=False).generate_from_frequencies(phrase_freq_neg)
            plt.figure(figsize=(12, 5))
            plt.imshow(wc_neg, interpolation="bilinear")
            plt.axis("off")
            plt.title(f"Negative phrases - {aspect}")
            plt.tight_layout()
            plt.savefig(OUTPUT_DIR / f"wordcloud_{aspect.replace(' ', '_').lower()}_negative.png", dpi=300, bbox_inches="tight")
            plt.close()
    
    # Top keywords by sentiment for this aspect
    print(f"\n  Top positive phrases for '{aspect}':")
    if top_phrases_pos:
        for phrase, freq in top_phrases_pos[:5]:
            print(f"    - {phrase}: {freq}")
    
    print(f"  Top negative phrases for '{aspect}':")
    if top_phrases_neg:
        for phrase, freq in top_phrases_neg[:5]:
            print(f"    - {phrase}: {freq}")

# Save per-aspect summary
per_aspect_summary = pd.DataFrame(per_aspect_data)
per_aspect_summary.to_csv(OUTPUT_DIR / "per_aspect_summary.csv", index=False)
print("\n✓ Per-aspect summary saved to per_aspect_summary.csv")


# ==========================================
# 9. XUẤT DỮ LIỆU CHO BI DASHBOARD
# ==========================================
sentiment_summary = sentiment_counts.copy()
sentiment_summary["ratio_pct"] = (sentiment_summary["count"] / total_reviews * 100).round(2)
sentiment_summary["overall_nss"] = round(nss, 2)

enriched_df = df.copy()
enriched_df["overall_nss"] = round(nss, 2)

fact_reviews = enriched_df[["review", "aspect", "sentiment_norm", "char_len", "word_count"]].copy()
fact_reviews["review_id"] = range(1, len(fact_reviews) + 1)
fact_reviews = fact_reviews[["review_id", "review", "aspect", "sentiment_norm", "char_len", "word_count"]]

dim_aspect = (
    aspect_nss[["aspect", "total_reviews", "positive", "negative", "nss"]]
    .sort_values("nss", ascending=False)
    .reset_index(drop=True)
)
dim_aspect["aspect_id"] = range(1, len(dim_aspect) + 1)
dim_aspect = dim_aspect[["aspect_id", "aspect", "total_reviews", "positive", "negative", "nss"]]

dim_sentiment = sentiment_summary[["sentiment", "count", "ratio_pct", "overall_nss"]].copy()
dim_sentiment["sentiment_id"] = range(1, len(dim_sentiment) + 1)
dim_sentiment = dim_sentiment[["sentiment_id", "sentiment", "count", "ratio_pct", "overall_nss"]]

keyword_phrase_df = keyword_df[keyword_df["feature_type"] == "phrase"].copy()

pivot.to_csv("aspect_sentiment_analysis.csv")
sentiment_summary.to_csv(OUTPUT_DIR / "bi_sentiment_summary.csv", index=False)
aspect_nss.to_csv(OUTPUT_DIR / "bi_aspect_nss.csv", index=False)
keyword_df.to_csv(OUTPUT_DIR / "bi_keyword_reason.csv", index=False)
enriched_df.to_csv(OUTPUT_DIR / "absa_eda_enriched.csv", index=False)
fact_reviews.to_csv(OUTPUT_DIR / "bi_fact_reviews.csv", index=False)
dim_aspect.to_csv(OUTPUT_DIR / "bi_dim_aspect.csv", index=False)
dim_sentiment.to_csv(OUTPUT_DIR / "bi_dim_sentiment.csv", index=False)
keyword_phrase_df.to_csv(OUTPUT_DIR / "bi_keyword_phrase.csv", index=False)


# ==========================================
# 10. PLOTLY DASHBOARD (INTERACTIVE)
# ==========================================
if PLOTLY_AVAILABLE:
    sentiment_plot_df = sentiment_summary.copy()
    sentiment_plot_df["label"] = sentiment_plot_df.apply(
        lambda row: f"{row['sentiment']} ({row['ratio_pct']}%)", axis=1
    )

    fig_sentiment = px.pie(
        sentiment_plot_df,
        values="count",
        names="label",
        hole=0.5,
        color="sentiment",
        color_discrete_map={"positive": "#2ca02c", "neutral": "#9e9e9e", "negative": "#d62728"},
        title=f"Cơ cấu cảm xúc (NSS = {nss:.2f}%)",
    )
    fig_sentiment.update_traces(textposition="inside", textinfo="percent+label")
    save_plotly_fig(fig_sentiment, "plotly_sentiment_donut.html")

    aspect_plot_df = aspect_nss.sort_values("nss", ascending=False).copy()
    fig_aspect_nss = px.bar(
        aspect_plot_df,
        x="nss",
        y="aspect",
        orientation="h",
        color="nss",
        color_continuous_scale=["#d62728", "#f0f0f0", "#2ca02c"],
        title="NSS theo Aspect",
        labels={"nss": "NSS (%)", "aspect": "Aspect"},
    )
    fig_aspect_nss.add_vline(x=0, line_width=1, line_color="black")
    save_plotly_fig(fig_aspect_nss, "plotly_aspect_nss.html")

    heatmap_df = pivot.reindex(columns=["positive", "neutral", "negative"], fill_value=0)
    fig_heatmap = go.Figure(
        data=go.Heatmap(
            z=heatmap_df.values,
            x=heatmap_df.columns,
            y=heatmap_df.index,
            colorscale="Blues",
            text=heatmap_df.values,
            texttemplate="%{text}",
        )
    )
    fig_heatmap.update_layout(title="Aspect vs Sentiment (Interactive)")
    save_plotly_fig(fig_heatmap, "plotly_aspect_sentiment_heatmap.html")

    positive_phrase_plot = keyword_phrase_df[keyword_phrase_df["sentiment_group"] == "positive"].head(10)
    negative_phrase_plot = keyword_phrase_df[keyword_phrase_df["sentiment_group"] == "negative"].head(10)
    phrase_driver_df = pd.concat([positive_phrase_plot, negative_phrase_plot], ignore_index=True)

    fig_phrase_driver = px.bar(
        phrase_driver_df,
        x="frequency",
        y="keyword",
        orientation="h",
        color="sentiment_group",
        barmode="group",
        color_discrete_map={"positive": "#2ca02c", "negative": "#d62728"},
        title="Top cụm từ tích cực và tiêu cực",
        labels={"keyword": "Cụm từ", "frequency": "Tần suất"},
    )
    save_plotly_fig(fig_phrase_driver, "plotly_phrase_drivers.html")

    dashboard = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Tỷ trọng sentiment",
            "NSS theo aspect",
            "Aspect vs sentiment",
            "Top cụm từ tích cực/tiêu cực",
        ),
        specs=[[{"type": "domain"}, {"type": "xy"}], [{"type": "xy"}, {"type": "xy"}]],
        horizontal_spacing=0.12,
        vertical_spacing=0.14,
    )

    for trace in fig_sentiment.data:
        dashboard.add_trace(trace, row=1, col=1)
    for trace in fig_aspect_nss.data:
        dashboard.add_trace(trace, row=1, col=2)
    for trace in fig_heatmap.data:
        dashboard.add_trace(trace, row=2, col=1)
    for trace in fig_phrase_driver.data:
        dashboard.add_trace(trace, row=2, col=2)

    dashboard.update_layout(
        title=f"ABSA Dashboard - NSS {nss:.2f}%",
        template="plotly_white",
        height=900,
        showlegend=False,
    )
    save_plotly_fig(dashboard, "plotly_dashboard_absa.html")
    print("\nĐã tạo dashboard Plotly tại thư mục results.")
    
    # ==========================================
    # Per-Aspect Plotly Dashboards
    # ==========================================
    print("\nTạo dashboard Plotly riêng cho từng aspect...")
    for aspect in sorted(unique_aspects):
        aspect_df_temp = df[df["aspect"] == aspect]
        aspect_size = len(aspect_df_temp)
        
        aspect_sentiment_dist = aspect_df_temp["sentiment_norm"].value_counts().reindex(sentiment_order, fill_value=0)
        aspect_pos = int((aspect_df_temp["sentiment_norm"] == "positive").sum())
        aspect_neg = int((aspect_df_temp["sentiment_norm"] == "negative").sum())
        aspect_nss_val = ((aspect_pos - aspect_neg) / aspect_size * 100) if aspect_size > 0 else 0
        
        # Sentiment pie chart for this aspect
        aspect_sentiment_plot_df = pd.DataFrame({
            "sentiment": sentiment_order,
            "count": [aspect_sentiment_dist[s] for s in sentiment_order]
        })
        aspect_sentiment_plot_df["pct"] = (aspect_sentiment_plot_df["count"] / aspect_sentiment_plot_df["count"].sum() * 100).round(1)
        aspect_sentiment_plot_df["label"] = aspect_sentiment_plot_df.apply(
            lambda row: f"{row['sentiment']} ({row['pct']}%)", axis=1
        )
        
        fig_aspect_sentiment = px.pie(
            aspect_sentiment_plot_df,
            values="count",
            names="label",
            color="sentiment",
            color_discrete_map={"positive": "#2ca02c", "neutral": "#9e9e9e", "negative": "#d62728"},
            title=f"Sentiment - {aspect} (NSS: {aspect_nss_val:.2f}%)"
        )
        fig_aspect_sentiment.update_traces(textposition="inside", textinfo="percent+label")
        
        # Word count distribution
        fig_aspect_wordcount = px.histogram(
            aspect_df_temp,
            x="word_count",
            nbins=30,
            title=f"Word Count Distribution - {aspect}",
            labels={"word_count": "Word Count"},
            color_discrete_sequence=["#1f77b4"]
        )
        
        # Sentiment by word count (scatter)
        fig_aspect_scatter = px.scatter(
            aspect_df_temp,
            x="word_count",
            y="char_len",
            color="sentiment_norm",
            color_discrete_map={"positive": "#2ca02c", "neutral": "#9e9e9e", "negative": "#d62728"},
            title=f"Review Length vs Sentiment - {aspect}",
            labels={"word_count": "Word Count", "char_len": "Character Length"}
        )
        
        # Combined dashboard for this aspect
        aspect_dashboard = make_subplots(
            rows=1,
            cols=3,
            subplot_titles=(f"Sentiment Distribution", "Word Count", "Length vs Sentiment"),
            specs=[[{"type": "domain"}, {"type": "xy"}, {"type": "xy"}]],
            horizontal_spacing=0.10
        )
        
        for trace in fig_aspect_sentiment.data:
            aspect_dashboard.add_trace(trace, row=1, col=1)
        for trace in fig_aspect_wordcount.data:
            aspect_dashboard.add_trace(trace, row=1, col=2)
        for trace in fig_aspect_scatter.data:
            aspect_dashboard.add_trace(trace, row=1, col=3)
        
        aspect_dashboard.update_layout(
            title=f"Aspect Dashboard: {aspect} (NSS: {aspect_nss_val:.2f}%, n={aspect_size})",
            template="plotly_white",
            height=500,
            showlegend=False
        )
        
        safe_aspect_name = aspect.replace(" ", "_").lower()
        save_plotly_fig(aspect_dashboard, f"plotly_aspect_{safe_aspect_name}_dashboard.html")
    
    print(f"✓ Đã tạo {len(unique_aspects)} dashboard Plotly riêng cho từng aspect")
else:
    print("\nChưa cài plotly, bỏ qua phần dashboard interactive. Cài bằng: pip install plotly")


# ==========================================
# 11. KHUYẾN NGHỊ CHIẾN LƯỢC (>= 3)
# ==========================================
high_volume_aspects = aspect_nss[aspect_nss["total_reviews"] >= max(3, int(total_reviews * 0.05))]
if high_volume_aspects.empty:
    high_volume_aspects = aspect_nss

best_aspect = high_volume_aspects.sort_values("nss", ascending=False).iloc[0]
worst_aspect = high_volume_aspects.sort_values("nss", ascending=True).iloc[0]

top_neg_keywords = keyword_df[
    (keyword_df["sentiment_group"] == "negative")
    & (keyword_df["feature_type"] == "phrase")
]["keyword"].head(5).tolist()
top_pos_keywords = keyword_df[
    (keyword_df["sentiment_group"] == "positive")
    & (keyword_df["feature_type"] == "phrase")
]["keyword"].head(5).tolist()

recommendations = [
    (
        "Ưu tiên xử lý điểm nghẽn chính ở aspect "
        f"'{worst_aspect['aspect']}' (NSS = {worst_aspect['nss']:.2f}%). "
        "Lập kế hoạch cải tiến theo các cụm từ phàn nàn nổi bật: "
        f"{', '.join(top_neg_keywords) if top_neg_keywords else 'chưa đủ dữ liệu cụm từ'}"
    ),
    (
        "Nhân rộng thế mạnh ở aspect "
        f"'{best_aspect['aspect']}' (NSS = {best_aspect['nss']:.2f}%). "
        "Đưa các điểm được khen vào thông điệp marketing và tiêu chuẩn vận hành: "
        f"{', '.join(top_pos_keywords) if top_pos_keywords else 'chưa đủ dữ liệu cụm từ'}"
    ),
    (
        "Thiết lập KPI NSS theo aspect trong dashboard BI: cảnh báo khi NSS giảm dưới 0% "
        "hoặc giảm >10 điểm trong kỳ để kích hoạt xử lý trong 48h."
    ),
]

with open(OUTPUT_DIR / "strategic_recommendations.txt", "w", encoding="utf-8") as f:
    f.write("KHUYẾN NGHỊ CHIẾN LƯỢC\n")
    for idx, rec in enumerate(recommendations, start=1):
        f.write(f"{idx}. {rec}\n")

print("\n===== DONE EDA (NSS + WORDCLOUD + BI EXPORT + PLOTLY + RECOMMENDATIONS) =====")