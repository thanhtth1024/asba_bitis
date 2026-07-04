# 🚀 QUICK START GUIDE - EDA Output

## ⚡ 5-Minute Quick View

### Bước 1: Xem Dashboard (30 giây)
```
Double-click: eda_output/results/plotly_dashboard_absa.html
```
✅ Xem tất cả 4 biểu đồ chính: Sentiment, Aspect NSS, Heatmap, Top Phrases

### Bước 2: Xem Per-Aspect Analysis (2 phút)
```
Mở từng file: eda_output/results/plotly_aspect_[aspect_name]_dashboard.html
```
Ví dụ:
- `plotly_aspect_chất_lượng_dashboard.html`
- `plotly_aspect_giá_cả_dashboard.html`
- `plotly_aspect_vận_chuyển_dashboard.html`

### Bước 3: Xem Professional Charts (2 phút)
```
Mở folder: eda_output/results/
Xem các file PNG có "professional_" prefix
- professional_sentiment_distribution.png
- professional_aspect_nss.png
- professional_top_keywords.png
```

✅ **Total: 5 phút bạn đã có cái nhìn tổng quát về tất cả dữ liệu!**

---

## 📊 Key Numbers to Remember

| Metric | Value |
|--------|-------|
| **Overall NSS** | 58.70% |
| **Positive Reviews** | 4,166 (75.3%) |
| **Best Aspect** | Hình thức (81.0% NSS) |
| **Worst Aspect** | Kích thước (7.9% NSS) |
| **Avg Review Length** | 26 words |

---

## 🎯 Next Steps

### For Executives (1 hour)
1. View: `plotly_dashboard_absa.html`
2. Read: `strategic_recommendations.txt`
3. Discuss action items from recommendations

### For Business Users (2-3 hours)
1. Import `BI_FACTS_Reviews.csv` to Power BI
2. Create visualizations following `BI_TOOLS_GUIDE.txt`
3. Set up automatic refresh schedule

### For Data Analysts (4+ hours)
1. Deep dive into all CSV files
2. Create custom calculations & KPIs
3. Build comprehensive BI dashboard
4. Set up alerts for NSS changes

---

## 📁 File Organization

```
eda_output/
├── results/
│   ├── 📊 Interactive Dashboards (HTML)
│   │   ├── plotly_dashboard_absa.html          ⭐ START HERE
│   │   ├── plotly_aspect_*.html                (7 per-aspect dashboards)
│   │   └── plotly_*.html                       (other interactive charts)
│   │
│   ├── 🎨 Professional Charts (PNG)
│   │   ├── professional_*.png                  ⭐ For Reports/Presentations
│   │   ├── aspect_detail_*.png                 (7 per-aspect charts)
│   │   ├── wordcloud_*.png                     (30+ word clouds)
│   │   └── *.png                               (other charts)
│   │
│   ├── 📈 BI-Ready Data (CSV)
│   │   ├── BI_FACTS_Reviews.csv                ⭐ Main data file (for BI tools)
│   │   ├── BI_DIM_Aspect.csv                   (Aspect dimension)
│   │   ├── BI_DIM_Sentiment.csv                (Sentiment dimension)
│   │   ├── BI_SUMMARY_Statistics.csv           (KPI metrics)
│   │   ├── BI_AspectSentiment_Crosstab.csv     (Pivot table)
│   │   ├── BI_Keywords_Phrases.csv             (Top keywords)
│   │   └── *.csv                               (other data files)
│   │
│   ├── 📝 Documentation
│   │   ├── BI_TOOLS_GUIDE.txt                  ⭐ Import guide
│   │   ├── strategic_recommendations.txt       (Business insights)
│   │   └── per_aspect_summary.csv              (Aspect metrics)
│   │
│   └── README.md                               (This file)
```

---

## 🖼️ File Type Guide

| Type | Format | How to Open | Best For |
|------|--------|-----------|----------|
| **Interactive Dashboard** | HTML | Double-click / Browser | Quick exploration, sharing |
| **Professional Charts** | PNG (300 DPI) | Image viewer / PowerPoint | Reports, presentations, printing |
| **BI Data** | CSV | Excel / Tableau / Power BI | Building dashboards |
| **Documentation** | TXT | Notepad / any editor | Reading guides & insights |

---

## 💡 Top Insights

### 🟢 Strengths (NSS > 70%)
- **Hình thức (81%)**: Thiết kế & bao bì rất được khách hàng ưa thích
- **Giá cả (79%)**: Mức giá hợp lý so với chất lượng

### 🟡 Opportunities (NSS 40-70%)
- **Chất lượng (64%)**: Cần cải tiến độ bền & chân tho
- **Dịch vụ (47%)**: Khách hàng muốn hỗ trợ tốt hơn
- **Vận chuyển (42%)**: Cần tăng tốc độ & giảm hỏng hộp

### 🔴 Critical Issues (NSS < 40%)
- **Kích thước (8%)**: Fitting issue lớn - cần hướng dẫn fit tốt hơn

---

## 🔧 How to Update Data

Khi có dữ liệu mới:

```bash
# 1. Replace input file
cp new_reviews.csv absa_output1.csv

# 2. Run analysis
python eda1.py

# 3. Refresh BI tools automatically (if connected to CSV)
```

All outputs will be regenerated automatically!

---

## 📞 FAQ

**Q: Làm sao để in các biểu đồ?**
A: Sử dụng các file PNG (đã 300 DPI). Hoặc từ HTML, dùng Print → Save as PDF

**Q: Tôi muốn thêm metric khác?**
A: Sửa `eda1.py` hoặc tạo custom fields trong BI tool

**Q: Làm sao để share dashboard với team?**
A: 
- Chia sẻ HTML files (không cần tools khác)
- Hoặc publish Power BI/Tableau report

**Q: Data này có real-time không?**
A: Không, cần chạy `python eda1.py` lại khi có data mới

---

## ✅ Checklist

- [ ] Mở `plotly_dashboard_absa.html` để xem dashboard
- [ ] Đọc `strategic_recommendations.txt` để hiểu insights
- [ ] Xem PNG files cho presentations
- [ ] Import CSV files vào BI tool nếu cần
- [ ] Set up automatic refresh schedule
- [ ] Share dashboard với team

---

**Ready to dive in? Start with: `plotly_dashboard_absa.html` 🎯**
