# 📊 EDA Output - Analysis of ABSA (Aspect-Based Sentiment Analysis) Reviews

## 📁 Folder Structure & File Descriptions

### 🎨 Professional Visualization Files (PNG)

#### Matplotlib/Seaborn Charts
- **professional_sentiment_distribution.png**: Biểu đồ cột chuyên nghiệp - Phân bố cảm xúc chính
- **professional_aspect_nss.png**: Biểu đồ thanh ngang - NSS (Net Sentiment Score) theo từng aspect
- **professional_aspect_count.png**: Biểu đồ thanh - Số lượng review theo aspect
- **professional_aspect_sentiment_heatmap.png**: Bản đồ nhiệt - Aspect vs Sentiment (%)
- **professional_length_analysis.png**: Phân tích độ dài review (4 biểu đồ kết hợp)
- **professional_top_keywords.png**: Top 12 từ khóa tích cực & tiêu cực

#### Original Analysis Charts
- **sentiment_distribution_with_nss.png**: Phân bố sentiment với NSS score
- **aspect_distribution.png**: Phân bố số lượng review theo aspect
- **aspect_nss.png**: NSS score theo aspect
- **aspect_vs_sentiment_heatmap.png**: Heatmap aspect vs sentiment
- **length_distribution.png**: Phân bố độ dài review (word count)

#### Per-Aspect Detail Charts
- **aspect_detail_[aspect_name].png**: 2-panel chart cho từng aspect
  - Trái: Phân bố sentiment
  - Phải: Phân bố word count

#### WordCloud Visualizations
- **wordcloud_positive.png**: WordCloud tất cả các từ khóa tích cực
- **wordcloud_negative.png**: WordCloud tất cả các từ khóa tiêu cực
- **wordcloud_[aspect]_positive.png**: Các cụm từ tích cực cho từng aspect
- **wordcloud_[aspect]_negative.png**: Các cụm từ tiêu cực cho từng aspect

---

### 📈 Interactive Plotly Dashboards (HTML)

Các file HTML này có thể mở trực tiếp trên trình duyệt:

- **plotly_sentiment_donut.html**: Dashboard Pie Chart - Tỷ lệ cảm xúc
- **plotly_aspect_nss.html**: Bar Chart - NSS by Aspect
- **plotly_aspect_sentiment_heatmap.html**: Interactive Heatmap
- **plotly_phrase_drivers.html**: Top Phrases - Positive vs Negative
- **plotly_dashboard_absa.html**: **DASHBOARD CHÍNH** (4 biểu đồ tổng hợp)
- **plotly_aspect_[aspect_name]_dashboard.html**: Dashboard riêng cho từng aspect (3-panel interactive)

**Cách sử dụng:** Nhấp đúp vào file HTML hoặc drag vào trình duyệt để xem dashboard tương tác

---

### 📊 Data Files for BI Tools (CSV)

Các file này được chuẩn bị để import vào **Tableau**, **Power BI**, hoặc **Google Data Studio**

#### ⭐ Main BI Files (dùng trước tiên):

1. **BI_FACTS_Reviews.csv** (File chính)
   - Columns: review_id, review, aspect, sentiment_norm, sentiment_label, char_len, word_count, date, year, month, week, overall_nss
   - 5,528 rows (mỗi review)
   - Dùng cho: Fact table trong BI model

2. **BI_DIM_Aspect.csv** (Dimension table)
   - Columns: Aspect_ID, Aspect, Total_Reviews, Positive_Count, Negative_Count, NSS_Percentage
   - 7 rows (7 aspects)
   - Dùng cho: Dimension lookup, master data

3. **BI_DIM_Sentiment.csv** (Dimension table)
   - Columns: Sentiment_ID, Sentiment, Sentiment_Label, Color_Code, Order
   - 3 rows (Positive, Neutral, Negative)
   - Dùng cho: Sentiment reference table

4. **BI_SUMMARY_Statistics.csv** (KPI table)
   - Các metric chính: Total Reviews, NSS, Average Length, etc.
   - Dùng cho: KPI cards trong dashboard

5. **BI_AspectSentiment_Crosstab.csv**
   - Bảng tổng hợp Aspect x Sentiment (dạng pivot)
   - Dùng để tạo matrix visualization

6. **BI_Keywords_Phrases.csv**
   - Columns: Keyword_ID, Keyword, Frequency, Sentiment_Group, Sentiment_Label, Feature_Type
   - Dùng cho: Text analysis & top phrases visualization

#### Supporting Files:

- **BI_FACTS_Reviews.csv**: Full dataset with all review details
- **absa_eda_enriched.csv**: Dataset đầy đủ (bao gồm overall_nss)
- **bi_fact_reviews.csv**: Simplified facts table
- **bi_dim_aspect.csv**, **bi_dim_sentiment.csv**: Additional dimension tables
- **per_aspect_summary.csv**: Thống kê tóm tắt theo aspect

---

### 📝 Analysis & Guide Files

- **BI_TOOLS_GUIDE.txt**: **HƯỚNG DẪN CHI TIẾT** - Cách import vào Tableau/Power BI
- **strategic_recommendations.txt**: Các khuyến nghị chiến lược dựa trên analysis

---

## 🎯 Key Metrics & Insights

```
Total Reviews:           5,528
Positive Reviews:        4,166 (75.3%)
Negative Reviews:        921   (16.7%)
Neutral Reviews:         441   (8.0%)

Overall NSS:             58.70%

Top Aspect (by NSS):     Hình thức (81.0%)
Bottom Aspect (by NSS):  Kích thước (7.9%)
```

### Aspect Breakdown:
| Aspect | Reviews | NSS | Status |
|--------|---------|-----|--------|
| Hình thức | 1,116 | 81.0% | ✅ Tuyệt vời |
| Giá cả | 774 | 78.7% | ✅ Tốt |
| Chất lượng | 1,604 | 63.7% | ⚠️ Cần cải tiến |
| Dịch vụ | 510 | 47.5% | ⚠️ Cần cải tiến |
| Vận chuyển | 991 | 41.8% | ❌ Xấu |
| Khác | 204 | 14.2% | ❌ Xấu |
| Kích thước | 329 | 7.9% | ❌ Xấu |

---

## 🚀 How to Use These Files

### Option 1: View Interactive Dashboards (Recommended for Quick Review)
1. Mở **plotly_dashboard_absa.html** trực tiếp trên trình duyệt
2. Tương tác với biểu đồ bằng hover, zoom, drag
3. Xem từng aspect dashboard: **plotly_aspect_[name]_dashboard.html**

### Option 2: Import to Tableau

1. **Bước 1:** Mở Tableau Desktop
2. **Bước 2:** New Data Source → Text File → Chọn **BI_FACTS_Reviews.csv**
3. **Bước 3:** Add Table → Chọn **BI_DIM_Aspect.csv**, **BI_DIM_Sentiment.csv**
4. **Bước 4:** Tạo Relationships:
   - aspect (FACTS) = Aspect (DIM_Aspect)
   - sentiment_norm (FACTS) = Sentiment (DIM_Sentiment)
5. **Bước 5:** Tạo Worksheets & Dashboard theo hướng dẫn trong **BI_TOOLS_GUIDE.txt**

### Option 3: Import to Power BI

1. **Bước 1:** Mở Power BI Desktop
2. **Bước 2:** Get Data → Text/CSV → Chọn **BI_FACTS_Reviews.csv**
3. **Bước 3:** Get Data → Thêm **BI_DIM_Aspect.csv**, **BI_DIM_Sentiment.csv**
4. **Bước 4:** Model tab → Tạo Relationships
5. **Bước 5:** Tạo Measures & Report theo **BI_TOOLS_GUIDE.txt**

### Option 4: Use Google Data Studio

1. Create new report
2. Add data source → Upload **BI_FACTS_Reviews.csv**
3. Design charts theo recommended visualizations trong guide

### Option 5: Static Report (Just view PNGs)

- Xem các PNG files trực tiếp hoặc ghép vào PowerPoint/Word
- Chúng đã được tối ưu hóa cho in ấn (300 DPI)

---

## 📌 Recommended Dashboard Structure

```
Page 1: Executive Summary
├─ KPI Cards (NSS %, Positive Count, Avg Length)
├─ Sentiment Distribution (Donut)
└─ NSS by Aspect (Bar chart)

Page 2: Aspect Deep Dive
├─ Aspect Selector (Slicer)
├─ Sentiment Distribution for Selected Aspect
├─ Top Keywords (Table)
└─ Trend Over Time (Line chart)

Page 3: Detailed Analysis
├─ All Reviews Table (with filters)
├─ Aspect vs Sentiment Matrix
└─ Length Distribution Analysis

Page 4: Keyword Analysis
├─ Top Positive Phrases
├─ Top Negative Phrases
└─ Keyword Frequency Trend
```

---

## 🔄 Data Refresh / Updates

Khi có dữ liệu mới:
1. Cập nhật **absa_output1.csv** (file input)
2. Chạy lại: `python eda1.py`
3. Tất cả CSV files & biểu đồ sẽ được tạo lại tự động
4. Refresh data source trong Tableau/PowerBI

---

## 📞 Support & Questions

- Xem **BI_TOOLS_GUIDE.txt** để có hướng dẫn chi tiết
- Xem **strategic_recommendations.txt** để hiểu các khuyến nghị
- Các file PNG có thể được in hoặc sử dụng trong PowerPoint presentations

---

**Generated:** 2026-05-08  
**Dataset:** absa_output1.csv (5,528 reviews)  
**Total Aspects:** 7  
**Total Unique Keywords:** 200+
