# 🚀 Interactive ABSA Dashboard - Quick Start

## 📊 Dashboard Tổng Quan

Đây là một **Streamlit Dashboard** tương tác, chạy 100% local trên máy tính của bạn.

**Đặc điểm:**
- ✅ Tương tác hoàn toàn (filters, selectors, downloads)
- ✅ Chạy trên local server (không cần internet)
- ✅ Load dữ liệu nhanh (cache tự động)
- ✅ Nhiều trang phân tích khác nhau
- ✅ Có thể mở trong trình duyệt bất kỳ

---

## 🎯 Các trang Dashboard

1. **📊 Dashboard Overview** - Tổng quan tất cả metrics
2. **🔍 Aspect Analysis** - Chi tiết từng aspect
3. **💬 Keywords Analysis** - Phân tích từ khóa
4. **📈 Sentiment Trends** - Xu hướng theo thời gian
5. **💡 Strategic Recommendations** - Các khuyến nghị hành động
6. **📋 Data Explorer** - Xem chi tiết từng review

---

## 🏃 Cách chạy Dashboard

### Option 1: Chạy file Python (Recommended)

```bash
# Mở PowerShell hoặc Command Prompt
# Navigate vào thư mục CK
cd d:\Chuyên đề 4\CK

# Chạy dashboard
python -m streamlit run dashboard.py
```

### Option 2: Chạy qua launcher script

```bash
python run_dashboard.py
```

### Option 3: Chạy từ VS Code

1. Mở `dashboard.py` trong VS Code
2. Bấm chuột phải → "Run Python File in Terminal"
3. Hoặc bấm F5

---

## 📱 Truy cập Dashboard

Sau khi chạy, dashboard sẽ tự động mở trong trình duyệt:

```
http://localhost:8501
```

Nếu không tự động mở, bạn có thể truy cập bằng tay bằng cách copy URL trên vào trình duyệt.

---

## ⚙️ Các tính năng

### Dashboard Overview
- **KPI Cards**: Total reviews, NSS, Positive/Negative count
- **Sentiment Distribution**: Pie chart
- **NSS by Aspect**: Ranked bar chart
- **Aspect vs Sentiment**: Interactive heatmap
- **Top Keywords**: Positive & Negative phrases

### Aspect Analysis
- Chọn một aspect để phân tích chi tiết
- Xem sentiment distribution
- Xem word count distribution
- Xem top positive & negative phrases cho aspect đó

### Keywords Analysis
- Filter theo Feature Type (Phrases/Words/All)
- Adjust minimum frequency
- Compare positive vs negative keywords
- Horizontal bar charts for easy comparison

### Sentiment Trends
- Monthly sentiment count trend
- Monthly NSS trend line
- Compare trends across multiple aspects
- Hover để xem exact values

### Data Explorer
- Filter reviews theo:
  - Sentiment
  - Aspect
  - Word count range
- View full review text
- Download filtered data as CSV

---

## 🔄 Refresh dữ liệu

Dashboard sử dụng caching để load nhanh. Nếu bạn cập nhật dữ liệu CSV:

```bash
# Xóa cache (tùy chọn)
streamlit cache clear

# Hoặc bấm "C" trên dashboard, sau đó refresh trình duyệt
```

---

## 🐛 Troubleshooting

### ❌ Error: "No module named 'streamlit'"

```bash
pip install streamlit plotly pandas
```

### ❌ Error: "Port 8501 already in use"

```bash
# Dùng port khác
streamlit run dashboard.py --server.port 8502
```

### ❌ Dashboard chậm

- Đây là lần đầu chạy, sẽ nhanh hơn lần tiếp theo
- Hãy chờ cache được tạo (~30 giây)

### ❌ Dữ liệu không cập nhật

- Bấm "C" trên console
- Refresh trình duyệt (F5)
- Hoặc stop server và chạy lại

---

## 📊 Giải thích các biểu đồ

### Sentiment Distribution
- **Green (Tích cực)**: Các reviews tích cực
- **Red (Tiêu cực)**: Các reviews phàn nàn
- **Gray (Trung lập)**: Reviews trung lập

### NSS Score Color
- **Green**: NSS > 60% (Tốt)
- **Yellow**: NSS 40-60% (Bình thường)
- **Red**: NSS < 40% (Cần cải tiến)

### Heatmap
- **Green cells**: Nhiều positive reviews
- **Red cells**: Nhiều negative reviews
- **Yellow cells**: Mixed sentiment

---

## 💾 Xuất dữ liệu

### Từ Data Explorer
1. Chọn filters
2. Bấm nút "📥 Download filtered data as CSV"
3. File sẽ được download tự động

### Từ các biểu đồ khác
- Di chuột qua biểu đồ
- Bấm nút "📷 Download plot as PNG" ở góc phải

---

## 🎨 Tùy chỉnh Dashboard

### Thay đổi style
Chỉnh sửa file `dashboard.py`:
- Dòng ~50: Thay đổi màu sắc
- Dòng ~40: Thay đổi layout

### Thêm trang mới
1. Copy section của một trang hiện tại
2. Thêm vào list `page` ở sidebar (dòng ~80)
3. Thêm `elif page == "..."` block

---

## 📞 Hỗ trợ

**Câu hỏi thường gặp:**

**Q: Làm sao để chia sẻ dashboard với người khác?**
A: Có thể deploy lên Streamlit Cloud (miễn phí), hoặc chia sẻ file code & dữ liệu

**Q: Dashboard có thể update real-time không?**
A: Có, nếu bạn set up schedule chạy lại eda1.py hàng ngày

**Q: Tôi muốn thêm biểu đồ khác?**
A: Xem Streamlit documentation: https://docs.streamlit.io

**Q: Phát triển trên máy khác được không?**
A: Có, copy toàn bộ folder CK sang máy khác, cài dependencies, chạy lại

---

## 🚀 Lệnh nhanh

```bash
# Chạy dashboard
streamlit run dashboard.py

# Chạy với port custom
streamlit run dashboard.py --server.port 8502

# Chạy ở chế độ headless (không mở browser)
streamlit run dashboard.py --logger.level=off --client.showErrorDetails=false

# Xem version Streamlit
streamlit version

# Clear cache
streamlit cache clear
```

---

**Enjoy your Interactive Dashboard! 🎉**

Nếu có vấn đề, hãy check terminal output để xem error message.
