# 📋 Complete Output File Index

Generated: 2026-05-08 | Source: absa_output1.csv | Total Reviews: 5,528

---

## 🎯 START HERE

| File | Purpose | Format | Action |
|------|---------|--------|--------|
| **QUICK_START.md** | 5-minute guide | Markdown | Read this first! |
| **README.md** | Complete documentation | Markdown | Detailed reference |
| **plotly_dashboard_absa.html** | Main interactive dashboard | HTML | Double-click to open |

---

## 📊 INTERACTIVE DASHBOARDS (HTML)

### Main Dashboards
- `plotly_dashboard_absa.html` - **MAIN DASHBOARD** (4-in-1: Sentiment, NSS, Heatmap, Phrases)
- `plotly_sentiment_donut.html` - Sentiment distribution (Pie/Donut chart)
- `plotly_aspect_nss.html` - NSS by aspect (Bar chart)
- `plotly_aspect_sentiment_heatmap.html` - Aspect vs Sentiment matrix
- `plotly_phrase_drivers.html` - Top positive & negative phrases

### Per-Aspect Dashboards (7 total)
- `plotly_aspect_chất_lượng_dashboard.html` - Quality analysis
- `plotly_aspect_giá_cả_dashboard.html` - Price analysis
- `plotly_aspect_hình_thức_dashboard.html` - Form/Presentation analysis
- `plotly_aspect_dịch_vụ_cửa_hàng_dashboard.html` - Service analysis
- `plotly_aspect_vận_chuyển_dashboard.html` - Shipping analysis
- `plotly_aspect_kích_thước_dashboard.html` - Size analysis
- `plotly_aspect_khác_dashboard.html` - Other analysis

**Total: 13 interactive HTML dashboards**

---

## 🎨 PROFESSIONAL CHARTS FOR PRESENTATIONS (PNG - 300 DPI)

### Professional Series (Recommended for reports)
- `professional_sentiment_distribution.png` - Bar chart with values
- `professional_aspect_nss.png` - Horizontal bar chart with color coding
- `professional_aspect_count.png` - Review count by aspect
- `professional_aspect_sentiment_heatmap.png` - Percentage heatmap
- `professional_length_analysis.png` - 4-panel analysis (distribution, boxplot, scatter)
- `professional_top_keywords.png` - Top positive & negative phrases

### Original Analysis Charts
- `sentiment_distribution_with_nss.png` - Sentiment with NSS score
- `aspect_distribution.png` - Aspect frequency distribution
- `aspect_nss.png` - NSS bar chart
- `aspect_vs_sentiment_heatmap.png` - Count heatmap
- `length_distribution.png` - Word count distribution

### Per-Aspect Detail Charts (7 total)
- `aspect_detail_chất_lượng.png`
- `aspect_detail_giá_cả.png`
- `aspect_detail_hình_thức.png`
- `aspect_detail_dịch_vụ_cửa_hàng.png`
- `aspect_detail_vận_chuyển.png`
- `aspect_detail_kích_thước.png`
- `aspect_detail_khác.png`

Each shows: Sentiment distribution + Word count distribution

### WordCloud Visualizations (30 total)
- `wordcloud_positive.png` - All positive terms
- `wordcloud_negative.png` - All negative terms
- `wordcloud_[aspect]_positive.png` (7x) - Positive terms per aspect
- `wordcloud_[aspect]_negative.png` (7x) - Negative terms per aspect

**Total: 45+ PNG images ready for presentations**

---

## 📈 BI-READY DATA FILES (CSV)

### ⭐ PRIMARY FILES (Use these first)

| File | Rows | Columns | Purpose | Use In |
|------|------|---------|---------|--------|
| **BI_FACTS_Reviews.csv** | 5,528 | 12 | Main fact table | Tableau, Power BI, SQL |
| **BI_DIM_Aspect.csv** | 7 | 6 | Aspect dimension | All BI tools |
| **BI_DIM_Sentiment.csv** | 3 | 5 | Sentiment dimension | All BI tools |
| **BI_SUMMARY_Statistics.csv** | 10 | 2 | KPI metrics | Dashboard cards |
| **BI_AspectSentiment_Crosstab.csv** | 7 | 4 | Pivot table | Matrix visualization |
| **BI_Keywords_Phrases.csv** | 150+ | 6 | Top keywords | Text analysis |

### Supporting CSV Files

| File | Purpose |
|------|---------|
| `absa_eda_enriched.csv` | Full dataset with all enriched fields |
| `bi_fact_reviews.csv` | Simplified facts table |
| `bi_dim_aspect.csv` | Alternative aspect dimension |
| `bi_dim_sentiment.csv` | Alternative sentiment dimension |
| `bi_sentiment_summary.csv` | Sentiment summary statistics |
| `bi_aspect_nss.csv` | NSS by aspect |
| `bi_keyword_reason.csv` | Keywords/reasons |
| `bi_keyword_phrase.csv` | Phrases only |
| `per_aspect_summary.csv` | Per-aspect statistics |
| `product_line_monthly_nss.csv` | Monthly trends (legacy) |
| `product_line_monthly_aspect_nss.csv` | Monthly aspect trends (legacy) |

**Total: 17 CSV files**

---

## 📝 DOCUMENTATION & GUIDES

| File | Content | Read Time |
|------|---------|-----------|
| `BI_TOOLS_GUIDE.txt` | Detailed import guide for Tableau & Power BI | 15 min |
| `strategic_recommendations.txt` | Business insights & action items | 5 min |
| `README.md` | Complete documentation & file descriptions | 20 min |
| `QUICK_START.md` | 5-minute quick start guide | 5 min |
| `INDEX.md` | This file - Quick reference | 5 min |

---

## 📊 DATA SCHEMA

### BI_FACTS_Reviews.csv Structure
```
Columns:
- review_id: Sequential ID
- review: Full review text
- aspect: Product aspect (Quality, Price, Shipping, etc.)
- sentiment_norm: Normalized sentiment (positive/negative/neutral)
- sentiment_label: Vietnamese label (Tích cực/Tiêu cực/Trung lập)
- char_len: Character length of review
- word_count: Word count
- date: Date of review
- year: Year extracted from date
- month: Month extracted from date
- week: Week number
- overall_nss: Overall NSS percentage
```

### BI_DIM_Aspect.csv Structure
```
Columns:
- Aspect_ID: Sequential ID
- Aspect: Aspect name
- Total_Reviews: Number of reviews
- Positive_Count: Number of positive reviews
- Negative_Count: Number of negative reviews
- NSS_Percentage: Net Sentiment Score (%)
```

### BI_DIM_Sentiment.csv Structure
```
Columns:
- Sentiment_ID: Sequential ID
- Sentiment: Technical name (positive/negative/neutral)
- Sentiment_Label: Vietnamese label
- Color_Code: Recommended color (#RGB)
- Order: Display order
```

---

## 🔍 KEY METRICS

```
Total Reviews:                5,528
├─ Positive:                  4,166 (75.3%)
├─ Neutral:                     441 (8.0%)
└─ Negative:                     921 (16.7%)

Overall NSS:                  58.70%

By Aspect (NSS):
├─ Hình thức:                 81.0% ✅ Excellent
├─ Giá cả:                    78.7% ✅ Excellent
├─ Chất lượng:                63.7% ⚠️ Good
├─ Dịch vụ:                   47.5% ⚠️ Fair
├─ Vận chuyển:                41.8% ⚠️ Poor
├─ Khác:                      14.2% ❌ Very Poor
└─ Kích thước:                 7.9% ❌ Critical

Average Review Length:        26.2 words (112.8 chars)
Date Range:                   2025-02-18 to 2026-03-21
Total Keywords Analyzed:      200+
```

---

## 🎯 RECOMMENDED USAGE BY ROLE

### 👔 Executive / Manager (30 min)
1. Open: `plotly_dashboard_absa.html`
2. Read: `strategic_recommendations.txt`
3. View: `professional_aspect_nss.png` for presentation

### 📊 Business Analyst (2 hours)
1. Read: `BI_TOOLS_GUIDE.txt`
2. Import: `BI_FACTS_Reviews.csv` to Power BI/Tableau
3. Create: Custom dashboard following guide
4. Export: Reports using PNG files

### 🔧 Data Analyst (4+ hours)
1. Load all CSV files to database
2. Create custom calculations
3. Build comprehensive BI model
4. Set up automated reporting

### 📱 Marketing Team (1 hour)
1. View: WordClouds for keyword insights
2. Read: `strategic_recommendations.txt`
3. Use: PNG files for campaigns & presentations

---

## 🔄 FILE GENERATION DETAILS

- **Script:** eda1.py
- **Input:** absa_output1.csv
- **Output Directory:** eda_output/results/
- **Generation Time:** ~2-3 minutes
- **Total Files Generated:** 70+
- **Total Data Size:** ~15 MB

---

## 📥 HOW TO USE EACH FILE TYPE

### 1️⃣ HTML Files (Interactive)
```
Action: Double-click or drag into browser
Best for: Exploration, interactive analysis, sharing via email/web
Note: No special software needed
```

### 2️⃣ PNG Files (Static Charts)
```
Action: View with image viewer or insert into presentations
Best for: Reports, PowerPoint, printing
Resolution: 300 DPI (print-quality)
```

### 3️⃣ CSV Files (Data)
```
Action: Import to Excel, Tableau, Power BI, SQL, Python
Best for: Further analysis, dashboard building
Size: Optimized for performance
```

### 4️⃣ TXT/MD Files (Documentation)
```
Action: Open with notepad, Markdown viewer, or browser
Best for: Learning, reference, guides
```

---

## ✅ QUICK CHECKLIST

- [ ] Read QUICK_START.md (5 min)
- [ ] Open plotly_dashboard_absa.html (view main dashboard)
- [ ] Read strategic_recommendations.txt (understand insights)
- [ ] View professional_*.png files (for presentations)
- [ ] Import BI_FACTS_Reviews.csv to BI tool (if building dashboard)
- [ ] Follow BI_TOOLS_GUIDE.txt (detailed instructions)
- [ ] Share outputs with team

---

## 🔗 FILE RELATIONSHIPS

```
Data Flow:
absa_output1.csv
    ↓
eda1.py (analysis script)
    ├─→ BI_FACTS_Reviews.csv (main data)
    │   ├─→ BI_DIM_Aspect.csv (lookup)
    │   └─→ BI_DIM_Sentiment.csv (lookup)
    │
    ├─→ Professional Charts (PNG files)
    │   └─→ Used in presentations/reports
    │
    ├─→ Interactive Dashboards (HTML files)
    │   └─→ Shared with stakeholders
    │
    └─→ Documentation
        ├─→ BI_TOOLS_GUIDE.txt
        ├─→ strategic_recommendations.txt
        └─→ README.md
```

---

**Last Updated:** 2026-05-08  
**Version:** 1.0  
**Status:** ✅ Ready for Use
