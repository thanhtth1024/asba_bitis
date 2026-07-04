import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from pathlib import Path
from collections import Counter
import re

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="ABSA Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .positive { color: #2ecc71; font-weight: bold; }
    .negative { color: #e74c3c; font-weight: bold; }
    .neutral { color: #95a5a6; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATA
# ==========================================
@st.cache_data
def load_data():
    data_path = Path("eda_output/results")
    
    # Load main data
    df = pd.read_csv(data_path / "BI_FACTS_Reviews.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df.columns = df.columns.astype(str)
    
    # Load dimension tables
    dim_aspect = pd.read_csv(data_path / "BI_DIM_Aspect.csv")
    dim_aspect.columns = dim_aspect.columns.astype(str)
    
    dim_sentiment = pd.read_csv(data_path / "BI_DIM_Sentiment.csv")
    dim_sentiment.columns = dim_sentiment.columns.astype(str)
    
    keywords = pd.read_csv(data_path / "BI_Keywords_Phrases.csv")
    keywords.columns = keywords.columns.astype(str)
    
    summary_stats = pd.read_csv(data_path / "BI_SUMMARY_Statistics.csv")
    summary_stats.columns = summary_stats.columns.astype(str)
    
    aspect_nss = pd.read_csv(data_path / "bi_aspect_nss.csv")
    aspect_nss.columns = aspect_nss.columns.astype(str)
    
    return df, dim_aspect, dim_sentiment, keywords, summary_stats, aspect_nss

df, dim_aspect, dim_sentiment, keywords, summary_stats, aspect_nss = load_data()

# ==========================================
# HELPER FUNCTIONS
# ==========================================
def get_metric_value(metric_name):
    """Get metric value from summary stats"""
    row = summary_stats[summary_stats["Metric"] == metric_name]
    if not row.empty:
        return row.iloc[0]["Value"]
    return "N/A"

def get_color_by_sentiment(sentiment):
    """Get color based on sentiment"""
    if sentiment == "positive":
        return "#2ecc71"
    elif sentiment == "negative":
        return "#e74c3c"
    else:
        return "#95a5a6"


def count_keyword_occurrences(review_series, keyword):
    """Count occurrences of a keyword string across a pandas Series of reviews."""
    if pd.isna(keyword):
        return 0
    kw = str(keyword).strip().lower()
    if not kw:
        return 0
    pattern = re.escape(kw)
    texts = review_series.fillna("").astype(str).str.lower()
    return int(texts.str.count(pattern).sum())


# =========================
# RULE-BASED ASPECT KEYWORDS
# =========================
ASPECT_KEYWORDS = {

    # =========================
    # 1. VẬN CHUYỂN
    # =========================
    "Vận chuyển": [
        "giao", "ship", "vận chuyển", "đóng gói", "đóng hộp",
        "đóng gói kỹ", "đóng gói cẩn thận", "shipper",
        "giao hàng", "giao nhanh", "giao chậm", "trễ",
        "đúng hẹn", "đúng giờ", "delay", "giao siêu nhanh",
        "móp méo", "rách hộp", "hộp méo", "bao bì",
        "kiện hàng", "kiện", "bưu kiện",
        "nhận hàng", "nhận được hàng", "giao thiếu", "giao nhầm",
        "lazada", "shopee express", "ghn", "ghtk",
        "vận đơn","nhanh","chậm","bao bì","không móp méo","kỹ","cẩn thận","sơ sài"
    ],

    # =========================
    # 2. HÌNH THỨC
    # =========================
    "Hình thức": [
        "đẹp", "xinh", "xấu", "form", "form dáng",
        "kiểu", "mẫu", "mẫu mã", "thiết kế", "design",
        "style", "thời trang", "sang", "sang trọng",
        "cute", "ngầu", "basic", "hợp trend", "trendy",
        "màu", "màu sắc", "tone", "logo",
        "giống ảnh", "y hình", "đúng ảnh", "khác ảnh",
        "thẩm mỹ", "visual", "ngoại hình",
        "đường may", "đường chỉ", "chi tiết",
        "nhìn đẹp", "nhìn ổn", "nhìn xấu","như hình","hình","mô tả"
    ],

    # =========================
    # 3. CHẤT LƯỢNG
    # =========================
    "Chất lượng": [
        "chất lượng", "tốt", "xịn", "cao cấp", "bền",
        "êm", "êm chân", "êm ái", "thoải mái",
        "đi thích", "mang thích", "dễ chịu",
        "cứng", "mềm", "nóng", "thoáng", "thoáng khí",
        "da", "vải", "đế", "keo", "đường may",
        "bong", "rụng", "sút keo", "rách", "lỗi",
        "hỏng", "nứt", "trầy", "trơn",
        "đi lâu", "đi ổn", "đi tốt",
        "độ bền", "hoàn thiện", "gia công","mùi"
    ],

    # =========================
    # 4. KÍCH THƯỚC / SIZE
    # =========================
    "Kích thước": [
        "size", "sz", "form chân", "vừa", "vừa chân",
        "không vừa", "chật", "rộng", "quá rộng",
        "quá chật", "ôm chân", "fit", "fit chân",
        "dài", "ngắn", "lệch size", "size chuẩn",
        "size nhỏ", "size lớn", "size to", "size bé",
        "chuẩn size", "đúng size", "size số",
        "khớp", "không khớp","bảng kích cỡ","thêm size"
    ],

    # =========================
    # 5. CHI PHÍ / GIÁ
    # =========================
    "Giá cả": [
        "giá", "giá tiền", "giá cả", "rẻ", "mắc",
        "đắt", "hợp lý", "hời", "đáng tiền",
        "không đáng tiền", "quá đắt", "quá rẻ",
        "sale", "giảm giá", "khuyến mãi",
        "voucher", "coupon", "ưu đãi",
        "flash sale", "deal", "coin",
        "phí ship", "ship phí", "tiền ship",
        "giá tốt", "giá ổn", "giá cao"
    ],

    # =========================
    # 6. DỊCH VỤ CỬA HÀNG
    # =========================
    "Dịch vụ cửa hàng": [
        "shop", "cửa hàng", "người bán", "seller",
        "tư vấn", "hỗ trợ", "phản hồi", "rep",
        "rep tin nhắn", "trả lời", "trả lời nhanh",
        "cskh", "chăm sóc khách hàng",
        "thái độ", "nhiệt tình", "thân thiện",
        "khó chịu", "phục vụ", "dịch vụ",
        "đổi trả", "hoàn tiền", "bảo hành",
        "uy tín", "không uy tín", "scam",
        "hỗ trợ tốt", "support tốt","chậm","nhanh","không trả lời","không phản hồi","ủng hộ","không"
    ],

    # =========================
    # 7. KHÁC / GENERAL
    # =========================
    "Khác": [
        "ok", "ổn", "tạm", "bình thường",
        "được", "tạm ổn", "không sao",
        "5 sao", "10 điểm", "vote",
        "trộm vía", "haha", "hehe",
        "mua lại", "sẽ ủng hộ", "recommend",
        "okela", "good", "nice",
        "chưa dùng", "mới nhận", "đánh giá sau"
    ]
}


def match_aspect_keywords(review_series, aspect_name, top_n=10):
    """Return top matching rule-based keywords for an aspect from a Series of reviews.

    Returns a pandas DataFrame with columns ['keyword', 'count'] sorted by count desc.
    """
    keys = ASPECT_KEYWORDS.get(aspect_name)
    if not keys:
        return pd.DataFrame(columns=["keyword", "count"]) 

    rows = []
    for k in keys:
        c = count_keyword_occurrences(review_series, k)
        if c > 0:
            rows.append({"keyword": k, "count": c})

    if not rows:
        return pd.DataFrame(columns=["keyword", "count"]) 

    dfk = pd.DataFrame(rows).sort_values("count", ascending=False).reset_index(drop=True)
    return dfk.head(top_n)


# =========================
# RULE-BASED EXTRACTION PIPELINE
# =========================
def preprocess(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_chunks(text):
    if pd.isna(text):
        return []
    return re.split(r"[,.!?;]\s*|\s+và\s+|\s+nhưng\s+", text.lower())


def detect_aspect_keywords(text):
    """Return list of (aspect, keyword) matches found in text chunk."""
    t = preprocess(text)
    matches = []
    for aspect, keywords in ASPECT_KEYWORDS.items():
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", t):
                matches.append((aspect, kw))
    return matches


def analyze_aspect_reasons(aspect_name, top_n=10):
    """Aggregate matched rule-based keywords for an aspect and count associated sentiments.

    Returns a DataFrame with columns: keyword, count, positive, negative, neutral, net_pos
    """
    df_as = df[df["aspect"] == aspect_name]
    rows = []
    if df_as.empty:
        return pd.DataFrame(columns=["keyword", "count", "positive", "negative", "neutral", "net_pos"]) 

    for _, r in df_as.iterrows():
        review = r.get("review", "")
        sentiment = r.get("sentiment_norm", "neutral")
        chunks = split_chunks(review)
        for ch in chunks:
            ch = ch.strip()
            if not ch:
                continue
            for asp, kw in detect_aspect_keywords(ch):
                if asp == aspect_name:
                    rows.append({"keyword": kw, "sentiment": sentiment})

    if not rows:
        return pd.DataFrame(columns=["keyword", "count", "positive", "negative", "neutral", "net_pos"]) 

    dfm = pd.DataFrame(rows)
    agg = dfm.groupby("keyword").agg(
        count=("sentiment", "size"),
        positive=("sentiment", lambda s: int((s == "positive").sum())),
        negative=("sentiment", lambda s: int((s == "negative").sum())),
        neutral=("sentiment", lambda s: int((s == "neutral").sum()))
    ).reset_index()
    agg["net_pos"] = agg["positive"] - agg["negative"]
    result = agg.sort_values("count", ascending=False).head(top_n)

    # --- prepare helper list of all rule keywords for later trend analysis ---
    ALL_RULE_KEYWORDS = sorted({kw for kws in ASPECT_KEYWORDS.values() for kw in kws})

    # attach ALL_RULE_KEYWORDS to the function so callers can reuse without recomputing
    analyze_aspect_reasons.ALL_RULE_KEYWORDS = ALL_RULE_KEYWORDS

    return result


# =========================
# MONTHLY KEYWORD AGGREGATION
# =========================
def keyword_monthly_agg(df_in=None):
    """Aggregate rule-based keywords counts by month and sentiment.

    Returns a DataFrame with columns: keyword, year_month, count, positive, negative, neutral
    """
    if df_in is None:
        df_in = df
    df_dates = df_in[df_in["date"].notna()].copy()
    if df_dates.empty:
        return pd.DataFrame(columns=["keyword", "year_month", "count", "positive", "negative", "neutral"])

    df_dates["year_month"] = df_dates["date"].dt.to_period("M").astype(str)
    months = sorted(df_dates["year_month"].unique())
    keywords = sorted({kw for kws in ASPECT_KEYWORDS.values() for kw in kws})

    rows = []
    for kw in keywords:
        for m in months:
            sub = df_dates[df_dates["year_month"] == m]
            total = count_keyword_occurrences(sub["review"], kw)
            if total <= 0:
                continue
            pos = count_keyword_occurrences(sub[sub["sentiment_norm"] == "positive"]["review"], kw)
            neg = count_keyword_occurrences(sub[sub["sentiment_norm"] == "negative"]["review"], kw)
            neu = total - pos - neg
            rows.append({"keyword": kw, "year_month": m, "count": total, "positive": pos, "negative": neg, "neutral": neu})

    if not rows:
        return pd.DataFrame(columns=["keyword", "year_month", "count", "positive", "negative", "neutral"])

    return pd.DataFrame(rows)

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
st.sidebar.image("https://via.placeholder.com/200x60?text=ABSA+Dashboard", width='stretch')
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "📍 NAVIGATION",
    options=[
        "📊 Dashboard Overview",
        "🔍 Aspect Analysis",
        "💬 Keywords Analysis",
        "📈 Sentiment Trends",
        "💡 Strategic Recommendations",
        "📋 Data Explorer"
    ],
    key="navigation"
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
**📊 Dataset Info**
- Total Reviews: 5,528
- Aspects: 7
- Date Range: Feb 2025 - Mar 2026
- Analysis: ABSA (Aspect-Based)
""")

# ==========================================
# PAGE 1: DASHBOARD OVERVIEW
# ==========================================
if page == "📊 Dashboard Overview":
    st.title("📊 ABSA Dashboard - Overview")
    
    # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Reviews",
            int(get_metric_value("Total_Reviews")),
            delta=None
        )
    
    with col2:
        nss_value = float(get_metric_value("Overall_NSS"))
        st.metric(
            "Overall NSS",
            f"{nss_value:.2f}%",
            delta=None
        )
    
    with col3:
        positive_count = int(get_metric_value("Positive_Reviews"))
        st.metric(
            "Positive Reviews",
            f"{positive_count:,}",
            delta=f"+75.3%",
            delta_color="off"
        )
    
    with col4:
        negative_count = int(get_metric_value("Negative_Reviews"))
        st.metric(
            "Negative Reviews",
            f"{negative_count:,}",
            delta=f"-16.7%",
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    # Row 1: Sentiment Distribution & NSS by Aspect
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sentiment Distribution")
        sentiment_data = df["sentiment_label"].value_counts()
        colors = [get_color_by_sentiment(s) for s in sentiment_data.index]
        
        fig_sentiment = px.pie(
            values=sentiment_data.values,
            names=sentiment_data.index,
            color_discrete_sequence=colors,
            hole=0.4
        )
        fig_sentiment.update_layout(height=400, showlegend=True)
        st.plotly_chart(fig_sentiment, width='stretch')
    
    with col2:
        st.subheader("NSS by Aspect")
        aspect_nss_sorted = aspect_nss.sort_values("nss", ascending=False)
        colors_aspect = ["#2ecc71" if x > 60 else "#f39c12" if x > 40 else "#e74c3c" 
                        for x in aspect_nss_sorted["nss"]]
        
        fig_aspect = px.bar(
            aspect_nss_sorted,
            x="nss",
            y="aspect",
            orientation="h",
            color="nss",
            color_continuous_scale=["#e74c3c", "#f39c12", "#2ecc71"],
            labels={"nss": "NSS (%)", "aspect": ""},
            title=""
        )
        fig_aspect.update_layout(height=400, showlegend=False)
        fig_aspect.add_vline(x=0, line_width=2, line_color="black")
        st.plotly_chart(fig_aspect, width='stretch')
    
    st.markdown("---")
    
    # Row 2: Aspect vs Sentiment Heatmap & Top Keywords
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Aspect vs Sentiment Matrix")
        pivot_table = pd.crosstab(df["aspect"], df["sentiment_norm"])
        pivot_norm = pivot_table.div(pivot_table.sum(axis=1), axis=0) * 100
        
        fig_heatmap = go.Figure(
            data=go.Heatmap(
                z=pivot_norm.values,
                x=pivot_norm.columns,
                y=pivot_norm.index,
                colorscale="RdYlGn",
                text=np.round(pivot_norm.values, 1),
                texttemplate="%{text}%",
                zmid=50
            )
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, width='stretch')
    
    with col2:
        st.subheader("Top Keywords")
        # Separate positive and negative
        pos_keywords = keywords[keywords["Sentiment_Label"] == "Tích cực"].head(10)
        neg_keywords = keywords[keywords["Sentiment_Label"] == "Tiêu cực"].head(5)
        
        col_pos, col_neg = st.columns(2)
        
        with col_pos:
            st.write("🟢 **Top Positive**")
            fig_pos = px.bar(
                pos_keywords,
                y="Keyword",
                x="Frequency",
                orientation="h",
                color_discrete_sequence=["#2ecc71"]
            )
            fig_pos.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig_pos, width='stretch')
        
        with col_neg:
            st.write("🔴 **Top Negative**")
            fig_neg = px.bar(
                neg_keywords,
                y="Keyword",
                x="Frequency",
                orientation="h",
                color_discrete_sequence=["#e74c3c"]
            )
            fig_neg.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig_neg, width='stretch')


# ==========================================
# PAGE 2: ASPECT ANALYSIS
# ==========================================
elif page == "🔍 Aspect Analysis":
    st.title("🔍 Aspect Analysis - 7 Khía Cạnh")
    st.caption("Tổng quan so sánh đầy đủ 7 khía cạnh trong bộ dữ liệu ABSA.")

    aspect_summary = aspect_nss.sort_values("nss", ascending=False).copy()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Reviews", len(df))

    with col2:
        st.metric("Total Aspects", df["aspect"].nunique())

    with col3:
        best_aspect = aspect_summary.iloc[0]
        st.metric("Best Aspect NSS", f"{best_aspect['aspect']} ({best_aspect['nss']:.2f}%)")

    with col4:
        worst_aspect = aspect_summary.iloc[-1]
        st.metric("Lowest Aspect NSS", f"{worst_aspect['aspect']} ({worst_aspect['nss']:.2f}%)")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("NSS by Aspect")
        colors_aspect = ["#2ecc71" if x > 60 else "#f39c12" if x > 40 else "#e74c3c"
                         for x in aspect_summary["nss"]]

        fig_aspect = px.bar(
            aspect_summary,
            x="nss",
            y="aspect",
            orientation="h",
            color="nss",
            color_continuous_scale=["#e74c3c", "#f39c12", "#2ecc71"],
            labels={"nss": "NSS (%)", "aspect": ""},
            title=""
        )
        fig_aspect.update_layout(height=420, showlegend=False)
        fig_aspect.add_vline(x=0, line_width=2, line_color="black")
        st.plotly_chart(fig_aspect, width='stretch')

    with col2:
        st.subheader("Sentiment Mix by Aspect")
        aspect_pivot = pd.crosstab(df["aspect"], df["sentiment_label"])
        aspect_pivot = aspect_pivot.reindex(sorted(df["aspect"].unique()))

        fig_mix = px.bar(
            aspect_pivot.reset_index(),
            x="aspect",
            y=[col for col in aspect_pivot.columns if col in ["Tích cực", "Tiêu cực", "Trung lập"]],
            barmode="stack",
            color_discrete_map={"Tích cực": "#2ecc71", "Tiêu cực": "#e74c3c", "Trung lập": "#95a5a6"},
            labels={"value": "Reviews", "aspect": "Aspect", "variable": "Sentiment"}
        )
        fig_mix.update_layout(height=420, legend_title_text="Sentiment")
        st.plotly_chart(fig_mix, width='stretch')

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Aspect vs Sentiment Matrix")
        pivot_table = pd.crosstab(df["aspect"], df["sentiment_norm"])
        pivot_norm = pivot_table.div(pivot_table.sum(axis=1), axis=0) * 100

        fig_heatmap = go.Figure(
            data=go.Heatmap(
                z=pivot_norm.values,
                x=pivot_norm.columns,
                y=pivot_norm.index,
                colorscale="RdYlGn",
                text=np.round(pivot_norm.values, 1),
                texttemplate="%{text}%",
                zmid=50
            )
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, width='stretch')

    with col2:
        st.subheader("Aspect Summary Table")
        st.dataframe(
            aspect_summary[["aspect", "total_reviews", "positive", "negative", "nss"]],
            width='stretch',
            height=400
        )

        # --- Rule-based keyword signals per aspect ---
        st.markdown("---")
        st.subheader("Tín hiệu từ khóa (rule-based)")
        st.caption("Hiển thị các từ/ cụm từ từ bộ luật `ASPECT_KEYWORDS` xuất hiện nhiều trong review của từng khía cạnh.")

        for _, arow in aspect_summary.iterrows():
            asp_name = arow["aspect"]
            nss_val = arow["nss"]
            df_as = df[df["aspect"] == asp_name]
            if df_as.empty:
                continue
            topk = match_aspect_keywords(df_as["review"], asp_name, top_n=10)
            with st.expander(f"{asp_name} — NSS: {nss_val:.1f}%"):
                if topk.empty:
                    st.info("Không tìm thấy từ khóa rule-based phù hợp trong tập review cho khía cạnh này.")
                else:
                    st.write(f"Status: {'Cần chú ý' if nss_val < 50 else 'Ổn'}")
                    st.table(topk)

                    # Show aggregated reason phrases with sentiment counts
                    reasons = analyze_aspect_reasons(asp_name, top_n=15)
                    if not reasons.empty:
                        st.subheader("Top câu/ cụm từ liên quan (với phân bố sentiment)")
                        st.dataframe(reasons, width='stretch', height=300)

    st.markdown("---")

    st.subheader("Quick Read by Aspect")
    aspect_cards = st.columns(4)

    for index, (_, row) in enumerate(aspect_summary.iterrows()):
        with aspect_cards[index % 4]:
            if row["nss"] >= 70:
                status = "Excellent"
                color = "#2ecc71"
            elif row["nss"] >= 50:
                status = "Good"
                color = "#f39c12"
            elif row["nss"] >= 30:
                status = "Needs work"
                color = "#e67e22"
            else:
                status = "Critical"
                color = "#e74c3c"

            st.markdown(
                f"""
                <div style='background-color: {color}18; padding: 12px; border-radius: 8px; margin-bottom: 12px; border-left: 4px solid {color};'>
                    <strong>{row['aspect']}</strong><br>
                    Total: {int(row['total_reviews'])}<br>
                    NSS: {row['nss']:.2f}%<br>
                    Status: {status}
                </div>
                """,
                unsafe_allow_html=True
            )


# ==========================================
# PAGE 3: KEYWORDS ANALYSIS
# ==========================================
elif page == "💬 Keywords Analysis":
    st.title("💬 Keyword & Phrase Analysis")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        analysis_type = st.radio(
            "Show",
            options=["Top Phrases", "Top Words", "All Keywords"],
            key="keyword_type"
        )
        
        min_frequency = st.slider(
            "Minimum Frequency",
            min_value=1,
            max_value=100,
            value=5
        )
        
        selected_keyword_aspects = st.multiselect(
            "Aspect (per-aspect view)",
            options=sorted(df["aspect"].dropna().unique()),
            default=[],
            help="Chọn khía cạnh để xem Top Phrases/Top Words/All Keywords riêng theo khía cạnh",
            key="keyword_aspects"
        )
    
    with col2:
        if analysis_type == "Top Phrases":
            # Phrases only
            phrases_data = keywords[keywords["Feature_Type"] == "phrase"].copy()
            phrases_data = phrases_data[phrases_data["Frequency"] >= min_frequency]
            
            col_pos, col_neg = st.columns(2)
            
            with col_pos:
                st.subheader("🟢 Top Positive Phrases")
                pos_phrases = phrases_data[phrases_data["Sentiment_Label"] == "Tích cực"].head(15)
                if not pos_phrases.empty:
                    fig_pos = px.bar(
                        pos_phrases,
                        y="Keyword",
                        x="Frequency",
                        orientation="h",
                        color_discrete_sequence=["#2ecc71"]
                    )
                    fig_pos.update_layout(height=600, showlegend=False)
                    st.plotly_chart(fig_pos, width='stretch')
                else:
                    st.info("No positive phrases found")
            
            with col_neg:
                st.subheader("🔴 Top Negative Phrases")
                neg_phrases = phrases_data[phrases_data["Sentiment_Label"] == "Tiêu cực"].head(15)
                if not neg_phrases.empty:
                    fig_neg = px.bar(
                        neg_phrases,
                        y="Keyword",
                        x="Frequency",
                        orientation="h",
                        color_discrete_sequence=["#e74c3c"]
                    )
                    fig_neg.update_layout(height=600, showlegend=False)
                    st.plotly_chart(fig_neg, width='stretch')
                else:
                    st.info("No negative phrases found")
        
        else:
            # All keywords or words
            keywords_filtered = keywords[keywords["Frequency"] >= min_frequency]
            
            if analysis_type == "Top Words":
                keywords_filtered = keywords_filtered[keywords_filtered["Feature_Type"] == "word"]
            
            # Compare sentiment groups
            col_pos, col_neg = st.columns(2)
            
            with col_pos:
                st.subheader("🟢 Positive Keywords")
                pos_kw = keywords_filtered[keywords_filtered["Sentiment_Label"] == "Tích cực"].head(20)
                if not pos_kw.empty:
                    fig_pos = px.bar(
                        pos_kw,
                        y="Keyword",
                        x="Frequency",
                        orientation="h",
                        color_discrete_sequence=["#2ecc71"]
                    )
                    fig_pos.update_layout(height=700, showlegend=False)
                    st.plotly_chart(fig_pos, width='stretch')
                else:
                    st.info("No keywords found")

        # --- Per-aspect view (keeps existing view above) ---
        st.markdown("---")
        st.subheader("By Aspect (per selected aspects)")

        if selected_keyword_aspects:
            # Prepare candidate keywords depending on analysis_type
            candidates = keywords[keywords["Frequency"] >= min_frequency].copy()
            if analysis_type == "Top Phrases":
                candidates = candidates[candidates["Feature_Type"] == "phrase"]
            elif analysis_type == "Top Words":
                candidates = candidates[candidates["Feature_Type"] == "word"]

            # limit candidates to top 50 to keep performance
            candidates = candidates.sort_values("Frequency", ascending=False).head(50)

            for asp in selected_keyword_aspects:
                with st.expander(f"{asp}"):
                    df_aspect = df[df["aspect"] == asp]
                    if df_aspect.empty:
                        st.info(f"No reviews for aspect: {asp}")
                        continue

                    # compute aspect-specific counts for candidate keywords
                    cand = candidates.copy()
                    cand["Aspect_Count"] = cand["Keyword"].apply(lambda k: count_keyword_occurrences(df_aspect["review"], k))
                    cand = cand[cand["Aspect_Count"] > 0].sort_values(["Aspect_Count", "Frequency"], ascending=False).head(30)

                    if cand.empty:
                        st.info("No keywords/phrases found in the selected aspect based on current filters.")
                        continue

                    # split positive/negative if available
                    pos = cand[cand["Sentiment_Label"] == "Tích cực"]
                    neg = cand[cand["Sentiment_Label"] == "Tiêu cực"]

                    colp, coln = st.columns(2)
                    with colp:
                        st.write("🟢 Positive")
                        if not pos.empty:
                            fig = px.bar(pos, y="Keyword", x="Aspect_Count", orientation="h", color_discrete_sequence=["#2ecc71"]) 
                            fig.update_layout(height=300, showlegend=False)
                            st.plotly_chart(fig, width='stretch')
                        else:
                            st.info("No positive keywords for this aspect")

                    with coln:
                        st.write("🔴 Negative")
                        if not neg.empty:
                            fig = px.bar(neg, y="Keyword", x="Aspect_Count", orientation="h", color_discrete_sequence=["#e74c3c"]) 
                            fig.update_layout(height=300, showlegend=False)
                            st.plotly_chart(fig, width='stretch')
                        else:
                            st.info("No negative keywords for this aspect")
        else:
            st.info("Select one or more aspects in the left panel to see per-aspect keyword views.")


# ==========================================
# PAGE 4: SENTIMENT TRENDS
# ==========================================
elif page == "📈 Sentiment Trends":
    st.title("📈 Sentiment Trends Over Time")
    
    # Create monthly data
    df_trend = df[df["date"].notna()].copy()
    df_trend["year_month"] = df_trend["date"].dt.to_period("M").astype(str)
    
    if len(df_trend) > 0:
        # Monthly sentiment trend
        monthly_sentiment = df_trend.groupby(["year_month", "sentiment_norm"]).size().unstack(fill_value=0)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Monthly Sentiment Count")
            fig_trend = px.line(
                monthly_sentiment.reset_index(),
                x="year_month",
                y=["positive", "negative", "neutral"],
                markers=True,
                color_discrete_map={
                    "positive": "#2ecc71",
                    "negative": "#e74c3c",
                    "neutral": "#95a5a6"
                }
            )
            fig_trend.update_layout(height=400, hovermode="x unified")
            st.plotly_chart(fig_trend, width='stretch')
        
        with col2:
            st.subheader("Monthly NSS Trend")
            monthly_nss = df_trend.groupby("year_month").apply(
                lambda x: pd.Series({
                    "positive": (x["sentiment_norm"] == "positive").sum(),
                    "negative": (x["sentiment_norm"] == "negative").sum(),
                    "total": len(x)
                })
            ).reset_index()
            monthly_nss["nss"] = ((monthly_nss["positive"] - monthly_nss["negative"]) / monthly_nss["total"] * 100)
            
            fig_nss = px.line(
                monthly_nss,
                x="year_month",
                y="nss",
                markers=True,
                color_discrete_sequence=["#3498db"],
                labels={"nss": "NSS (%)"}
            )
            fig_nss.add_hline(y=0, line_dash="dash", line_color="red")
            fig_nss.update_layout(height=400)
            st.plotly_chart(fig_nss, width='stretch')
        
        # Aspect trends
        st.subheader("NSS Trend by Aspect")
        
        selected_aspects = st.multiselect(
            "Select aspects to compare",
            options=sorted(df["aspect"].unique()),
            default=sorted(df["aspect"].unique())[:3],
            key="aspect_trend"
        )
        
        if selected_aspects:
            df_aspect_trend = df_trend[df_trend["aspect"].isin(selected_aspects)].copy()
            aspect_monthly = df_aspect_trend.groupby(["year_month", "aspect"]).apply(
                lambda x: pd.Series({
                    "positive": (x["sentiment_norm"] == "positive").sum(),
                    "negative": (x["sentiment_norm"] == "negative").sum(),
                    "total": len(x)
                })
            ).reset_index()
            aspect_monthly["nss"] = ((aspect_monthly["positive"] - aspect_monthly["negative"]) / aspect_monthly["total"] * 100)
            
            fig_aspect_trend = px.line(
                aspect_monthly,
                x="year_month",
                y="nss",
                color="aspect",
                markers=True,
                labels={"nss": "NSS (%)", "aspect": "Aspect"}
            )
            fig_aspect_trend.update_layout(height=450)
            st.plotly_chart(fig_aspect_trend, width='stretch')

        # -----------------------
        # Rule-based Keyword Trends
        # -----------------------
        st.markdown("---")
        st.subheader("Rule-based Keyword Trends")
        with st.expander("Show rule-based keyword trends"):
            kw_monthly = keyword_monthly_agg(df_trend)
            if kw_monthly.empty:
                st.info("No rule-based keyword matches found for trend analysis")
            else:
                top_keywords = kw_monthly.groupby('keyword')['count'].sum().sort_values(ascending=False).head(30).index.tolist()
                selected_kws = st.multiselect("Select keywords to plot", options=top_keywords, default=top_keywords[:6], key='select_kws')
                if selected_kws:
                    plot_df = kw_monthly[kw_monthly['keyword'].isin(selected_kws)].pivot(index='year_month', columns='keyword', values='count').fillna(0).reset_index()
                    fig_kw = px.line(plot_df, x='year_month', y=selected_kws, markers=True)
                    fig_kw.update_layout(height=400)
                    st.plotly_chart(fig_kw, width='stretch')

                months = sorted(kw_monthly['year_month'].unique())
                if len(months) >= 2:
                    col_kb, col_kc = st.columns(2)
                    with col_kb:
                        kw_base = st.selectbox("Baseline month (keywords)", options=months, index=max(0, len(months)-2), key='kw_base')
                    with col_kc:
                        kw_compare = st.selectbox("Compare month (keywords)", options=months, index=max(0, len(months)-1), key='kw_compare')

                    if kw_base and kw_compare and kw_base != kw_compare:
                        piv = kw_monthly.pivot_table(index='keyword', columns='year_month', values='count', fill_value=0)
                        if kw_base in piv.columns and kw_compare in piv.columns:
                            delta = (piv[kw_compare] - piv[kw_base]).sort_values(ascending=False)
                            top_inc = delta.head(10)
                            top_dec = delta.tail(10)

                            st.markdown("**Top keywords increasing**")
                            st.dataframe(top_inc.reset_index().rename(columns={kw_compare: 'delta'}), height=200)

                            st.markdown("**Top keywords decreasing**")
                            st.dataframe(top_dec.reset_index().rename(columns={kw_compare: 'delta'}), height=200)

        # -----------------------
        # Monthly Detailed Breakdown
        # -----------------------
        st.markdown("---")
        st.subheader("📅 Monthly Detailed Breakdown")
        
        # Table 1: Total reviews per month
        st.write("**Total Reviews by Month**")
        monthly_total = df_trend.groupby("year_month").size().reset_index(name="Total_Reviews")
        st.dataframe(monthly_total, width='stretch', height=300)
        
        # Table 2: Monthly breakdown by aspect and sentiment
        st.write("**Reviews by Month, Aspect & Sentiment**")
        
        # Create detailed breakdown
        aspect_sentiment_monthly = df_trend.groupby(["year_month", "aspect", "sentiment_label"]).size().reset_index(name="count")
        
        # Pivot to create a cleaner view
        if not aspect_sentiment_monthly.empty:
            pivot_detail = aspect_sentiment_monthly.pivot_table(
                index=["year_month", "aspect"],
                columns="sentiment_label",
                values="count",
                fill_value=0,
                aggfunc="sum"
            ).reset_index()
            
            # Add total column
            sentiment_cols = [col for col in pivot_detail.columns if col not in ["year_month", "aspect"]]
            pivot_detail["Total"] = pivot_detail[sentiment_cols].sum(axis=1)
            
            st.dataframe(pivot_detail, width='stretch', height=400)
            
            # Visualization: Stacked bar chart of aspect distribution by month
            st.write("**Aspect Distribution by Month (Stacked)**")
            monthly_aspect = df_trend.groupby(["year_month", "aspect"]).size().reset_index(name="count")
            fig_aspect_stack = px.bar(
                monthly_aspect,
                x="year_month",
                y="count",
                color="aspect",
                barmode="stack",
                labels={"count": "Reviews", "year_month": "Month", "aspect": "Aspect"},
                height=400
            )
            st.plotly_chart(fig_aspect_stack, width='stretch')
        
        # -----------------------
        # Month-to-month diagnostics
        # -----------------------
        st.markdown("---")
        st.subheader("Diagnostics: Why did sentiment change?")

        month_options = sorted(df_trend["year_month"].unique())
        if len(month_options) >= 2:
            col_a, col_b = st.columns(2)
            with col_a:
                month_base = st.selectbox("Baseline month", options=month_options, index=max(0, len(month_options)-2))
            with col_b:
                month_compare = st.selectbox("Compare month", options=month_options, index=max(0, len(month_options)-1))

            if month_base and month_compare and month_base != month_compare:
                df_base = df_trend[df_trend["year_month"] == month_base]
                df_cmp = df_trend[df_trend["year_month"] == month_compare]

                # counts by sentiment
                base_counts = df_base["sentiment_norm"].value_counts()
                cmp_counts = df_cmp["sentiment_norm"].value_counts()
                all_keys = sorted(set(list(base_counts.index) + list(cmp_counts.index)))
                delta = {k: int(cmp_counts.get(k, 0) - base_counts.get(k, 0)) for k in all_keys}

                st.write(f"Change from {month_base} → {month_compare}")
                fig_delta = px.bar(x=list(delta.keys()), y=list(delta.values()), labels={"x":"Sentiment","y":"Delta count"}, color=list(delta.values()), color_continuous_scale=["#e74c3c","#95a5a6","#2ecc71"]) 
                fig_delta.update_layout(height=300)
                st.plotly_chart(fig_delta, width='stretch')

                # Aspect-level contribution for positive and negative changes
                st.markdown("**Aspect contributions**")
                aspects = sorted(df["aspect"].dropna().unique())
                rows = []
                for asp in aspects:
                    b = ((df_trend[(df_trend["year_month"] == month_base) & (df_trend["aspect"] == asp) & (df_trend["sentiment_norm"] == "positive")]).shape[0])
                    c = ((df_trend[(df_trend["year_month"] == month_compare) & (df_trend["aspect"] == asp) & (df_trend["sentiment_norm"] == "positive")]).shape[0])
                    neg_b = ((df_trend[(df_trend["year_month"] == month_base) & (df_trend["aspect"] == asp) & (df_trend["sentiment_norm"] == "negative")]).shape[0])
                    neg_c = ((df_trend[(df_trend["year_month"] == month_compare) & (df_trend["aspect"] == asp) & (df_trend["sentiment_norm"] == "negative")]).shape[0])
                    rows.append({"aspect": asp, "pos_delta": c - b, "neg_delta": neg_c - neg_b})

                df_contrib = pd.DataFrame(rows).set_index("aspect")
                df_contrib["net_pos_change"] = df_contrib["pos_delta"] - df_contrib["neg_delta"]
                df_contrib_sorted = df_contrib.sort_values(by="net_pos_change", ascending=False)

                st.dataframe(df_contrib_sorted, width='stretch', height=300)

                # show top contributing aspects
                top_up = df_contrib_sorted[df_contrib_sorted["net_pos_change"] > 0].head(3)
                top_down = df_contrib_sorted[df_contrib_sorted["net_pos_change"] < 0].head(3)

                def show_top_phrases(aspect_name, kind="increase"):
                    st.markdown(f"**Top phrases for aspect: {aspect_name} ({kind})**")
                    df_a = df_trend[(df_trend["year_month"] == month_compare) & (df_trend["aspect"] == aspect_name)]
                    df_b = df_trend[(df_trend["year_month"] == month_base) & (df_trend["aspect"] == aspect_name)]
                    if df_a.empty and df_b.empty:
                        st.info("No reviews to inspect for this aspect/months")
                        return
                    # candidate phrases
                    cand = keywords[keywords["Feature_Type"] == "phrase"].sort_values("Frequency", ascending=False).head(100)
                    cand = cand.copy()
                    cand["count_cmp"] = cand["Keyword"].apply(lambda k: count_keyword_occurrences(df_a["review"], k))
                    cand["count_base"] = cand["Keyword"].apply(lambda k: count_keyword_occurrences(df_b["review"], k))
                    cand["delta"] = cand["count_cmp"] - cand["count_base"]
                    if kind == "increase":
                        cand = cand.sort_values("delta", ascending=False).head(10)
                    else:
                        cand = cand.sort_values("delta", ascending=True).head(10)

                    if cand.empty:
                        st.info("No phrase changes detected")
                        return
                    fig = px.bar(cand, y="Keyword", x="delta", orientation="h", color_discrete_sequence=["#3498db"]) 
                    fig.update_layout(height=320)
                    st.plotly_chart(fig, width='stretch')

                if not top_up.empty:
                    st.markdown("**Aspects driving improvement**")
                    for asp in top_up.index:
                        show_top_phrases(asp, kind="increase")

                if not top_down.empty:
                    st.markdown("**Aspects driving decline**")
                    for asp in top_down.index:
                        show_top_phrases(asp, kind="decline")
        else:
            st.info("Not enough months for diagnostics")
    else:
        st.warning("No date information available for trend analysis")


# ==========================================
# PAGE 5: STRATEGIC RECOMMENDATIONS
# ==========================================
elif page == "💡 Strategic Recommendations":
    st.title("💡 Strategic Recommendations")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🎯 Priority Actions")
        
        # Load recommendations from file
        try:
            with open("eda_output/results/strategic_recommendations.txt", "r", encoding="utf-8") as f:
                recommendations_text = f.read()
                st.text(recommendations_text)
        except:
            st.info("Recommendations file not found")
    
    with col2:
        st.subheader("📊 Aspect Performance")
        
        # Color-coded aspect status
        for _, row in aspect_nss.sort_values("nss", ascending=False).iterrows():
            nss = row["nss"]
            
            if nss >= 70:
                status = "✅ EXCELLENT"
                color = "#2ecc71"
            elif nss >= 50:
                status = "⚠️ GOOD"
                color = "#f39c12"
            elif nss >= 30:
                status = "⚠️ NEEDS WORK"
                color = "#e67e22"
            else:
                status = "🔴 CRITICAL"
                color = "#e74c3c"
            
            st.markdown(f"""
            <div style='background-color: {color}20; padding: 10px; border-radius: 5px; margin: 5px 0; border-left: 4px solid {color}'>
                <strong>{row['aspect']}</strong><br>
                NSS: {nss:.1f}% {status}
            </div>
            """, unsafe_allow_html=True)


# ==========================================
# PAGE 6: DATA EXPLORER
# ==========================================
elif page == "📋 Data Explorer":
    st.title("📋 Data Explorer")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_sentiment = st.multiselect(
            "Sentiment",
            options=df["sentiment_norm"].unique(),
            default=df["sentiment_norm"].unique(),
            key="filter_sentiment"
        )
    
    with col2:
        selected_aspect_explorer = st.multiselect(
            "Aspect",
            options=sorted(df["aspect"].unique()),
            default=sorted(df["aspect"].unique()),
            key="filter_aspect"
        )
    
    with col3:
        word_count_range = st.slider(
            "Word Count Range",
            min_value=int(df["word_count"].min()),
            max_value=int(df["word_count"].max()),
            value=(int(df["word_count"].min()), int(df["word_count"].max())),
            key="word_count_range"
        )
    
    # Apply filters
    df_filtered = df[
        (df["sentiment_norm"].isin(selected_sentiment)) &
        (df["aspect"].isin(selected_aspect_explorer)) &
        (df["word_count"] >= word_count_range[0]) &
        (df["word_count"] <= word_count_range[1])
    ]
    
    st.subheader(f"Showing {len(df_filtered)} reviews")
    
    # Display table
    st.dataframe(
        df_filtered[[
            "review", "aspect", "sentiment_label", "word_count", "date"
        ]].sort_values("date", ascending=False),
        width='stretch',
        height=500
    )
    
    # Download option
    csv = df_filtered.to_csv(index=False)
    st.download_button(
        label="📥 Download filtered data as CSV",
        data=csv,
        file_name="filtered_reviews.csv",
        mime="text/csv"
    )


# ==========================================
# FOOTER
# ==========================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 20px; color: #999;'>
    <p>📊 ABSA Dashboard | Aspect-Based Sentiment Analysis</p>
    <p>Last Updated: 2026-05-08 | Dataset: 5,528 Reviews | Aspects: 7</p>
</div>
""", unsafe_allow_html=True)
