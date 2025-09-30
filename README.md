# 🔬 Research Bot | Bot Nghiên Cứu

**English** | [Tiếng Việt](#tiếng-việt)

A unified research agent that automatically searches, analyzes, and ranks academic papers from multiple sources. Perfect for researchers who want to save time on literature review and paper discovery.

## ✨ Features

- **Multi-source Search**: Automatically searches papers from arXiv, Semantic Scholar, and PubMed
- **Quality Analysis**: Advanced scoring system to rank papers by quality metrics
- **Smart Filtering**: Time-based filtering and duplicate removal
- **Telegram Integration**: Automatically sends research reports to your Telegram
- **Comprehensive Reports**: Generates detailed markdown reports with analysis
- **Command Line Interface**: Easy-to-use CLI with flexible date filtering

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Internet connection
- Telegram Bot Token (optional, for notifications)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/research-bot.git
cd research-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your research topics and Telegram credentials in `unified_research_agent.py`:
```python
# Telegram Bot Configuration (optional)
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"

# Research Configuration
RESEARCH_TOPICS = [
    "machine learning security",
    "artificial intelligence ethics"
]
```

### Usage

#### Basic Usage
```bash
# Search papers from the last 30 days
python3 unified_research_agent.py

# Search papers from a specific date
python3 unified_research_agent.py 2025-09-01

# View help
python3 unified_research_agent.py --help
```

#### Using the Wrapper Script
```bash
# Interactive menu
./run_research.sh
```

## 📊 Quality Scoring System

The bot uses a sophisticated scoring system based on:

- **Citation Count** (30%): Number of times the paper has been cited
- **Venue Quality** (20%): Quality of the publication venue
- **Recency** (20%): How recent the paper is (favors newer research)
- **Abstract Quality** (15%): Length and technical depth of the abstract
- **Author Reputation** (15%): Number and reputation of authors

## 🔧 Configuration

### Research Topics
Edit the `RESEARCH_TOPICS` list in `unified_research_agent.py` to customize your research areas:

```python
RESEARCH_TOPICS = [
    "your research topic 1",
    "your research topic 2",
    # Add more topics as needed
]
```

### Quality Weights
Adjust the importance of different quality factors:

```python
QUALITY_WEIGHTS = {
    'citation_count': 0.3,
    'venue_quality': 0.2,
    'recency': 0.2,
    'abstract_quality': 0.15,
    'author_reputation': 0.15
}
```

## 📱 Telegram Integration

1. Create a Telegram bot via [@BotFather](https://t.me/botfather)
2. Get your chat ID by messaging [@userinfobot](https://t.me/userinfobot)
3. Update the configuration in the script:

```python
TELEGRAM_BOT_TOKEN = "your_bot_token_here"
TELEGRAM_CHAT_ID = "your_chat_id_here"
```

## 📋 Output

The bot generates:

- **Console Output**: Real-time progress and summary
- **Markdown Report**: Detailed analysis saved as `research_report_YYYYMMDD_HHMMSS.md`
- **Telegram Message**: Summary sent to your configured chat
- **Log File**: Detailed execution logs in `research_agent.log`

## 🛠 API Sources

- **arXiv**: Open access e-prints in STEM fields
- **Semantic Scholar**: AI-powered academic search engine
- **PubMed**: Biomedical and life science literature

## 📝 Example Report Structure

```markdown
# 🔬 RESEARCH REPORT - DD/MM/YYYY

## 📋 Overview
- Report Date: DD/MM/YYYY
- Research Topics: topic1, topic2
- Time Filter: YYYY-MM-DD
- Total Papers: XX

## 🏆 Top Quality Papers
[Ranked list of papers with quality scores]

## 📊 Statistics
[Source distribution and quality analysis]

## 🔍 Research Trends
[Trending keywords and insights]
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

---

# Tiếng Việt

**[English](#research-bot--bot-nghiên-cứu)** | Tiếng Việt

Một agent nghiên cứu tích hợp tự động tìm kiếm, phân tích và xếp hạng các bài báo khoa học từ nhiều nguồn. Hoàn hảo cho các nhà nghiên cứu muốn tiết kiệm thời gian trong việc rà soát tài liệu và khám phá bài báo mới.

## ✨ Tính Năng

- **Tìm kiếm đa nguồn**: Tự động tìm kiếm bài báo từ arXiv, Semantic Scholar và PubMed
- **Phân tích chất lượng**: Hệ thống chấm điểm tiên tiến để xếp hạng bài báo theo chất lượng
- **Lọc thông minh**: Lọc theo thời gian và loại bỏ trùng lặp
- **Tích hợp Telegram**: Tự động gửi báo cáo nghiên cứu đến Telegram của bạn
- **Báo cáo toàn diện**: Tạo báo cáo markdown chi tiết với phân tích
- **Giao diện dòng lệnh**: CLI dễ sử dụng với lọc ngày linh hoạt

## 🚀 Bắt Đầu Nhanh

### Yêu Cầu Hệ Thống

- Python 3.8+
- Kết nối Internet
- Telegram Bot Token (tùy chọn, cho thông báo)

### Cài Đặt

1. Clone repository:
```bash
git clone https://github.com/your-username/research-bot.git
cd research-bot
```

2. Cài đặt dependencies:
```bash
pip install -r requirements.txt
```

3. Cấu hình chủ đề nghiên cứu và thông tin Telegram trong `unified_research_agent.py`:
```python
# Cấu hình Telegram Bot (tùy chọn)
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"

# Cấu hình nghiên cứu
RESEARCH_TOPICS = [
    "machine learning security",
    "artificial intelligence ethics"
]
```

### Sử Dụng

#### Sử dụng cơ bản
```bash
# Tìm kiếm bài báo từ 30 ngày gần đây
python3 unified_research_agent.py

# Tìm kiếm bài báo từ một ngày cụ thể
python3 unified_research_agent.py 2025-09-01

# Xem hướng dẫn
python3 unified_research_agent.py --help
```

#### Sử dụng script wrapper
```bash
# Menu tương tác
./run_research.sh
```

## 📊 Hệ Thống Chấm Điểm Chất Lượng

Bot sử dụng hệ thống chấm điểm tinh vi dựa trên:

- **Số lượng trích dẫn** (30%): Số lần bài báo được trích dẫn
- **Chất lượng venue** (20%): Chất lượng của nơi xuất bản
- **Tính mới** (20%): Mức độ mới của bài báo (ưu tiên nghiên cứu mới hơn)
- **Chất lượng tóm tắt** (15%): Độ dài và chiều sâu kỹ thuật của tóm tắt
- **Uy tín tác giả** (15%): Số lượng và uy tín của các tác giả

## 🔧 Cấu Hình

### Chủ đề nghiên cứu
Chỉnh sửa danh sách `RESEARCH_TOPICS` trong `unified_research_agent.py` để tùy chỉnh lĩnh vực nghiên cứu:

```python
RESEARCH_TOPICS = [
    "chủ đề nghiên cứu 1",
    "chủ đề nghiên cứu 2",
    # Thêm nhiều chủ đề nếu cần
]
```

### Trọng số chất lượng
Điều chỉnh tầm quan trọng của các yếu tố chất lượng khác nhau:

```python
QUALITY_WEIGHTS = {
    'citation_count': 0.3,
    'venue_quality': 0.2,
    'recency': 0.2,
    'abstract_quality': 0.15,
    'author_reputation': 0.15
}
```

## 📱 Tích Hợp Telegram

1. Tạo Telegram bot qua [@BotFather](https://t.me/botfather)
2. Lấy chat ID bằng cách nhắn tin cho [@userinfobot](https://t.me/userinfobot)
3. Cập nhật cấu hình trong script:

```python
TELEGRAM_BOT_TOKEN = "your_bot_token_here"
TELEGRAM_CHAT_ID = "your_chat_id_here"
```

## 📋 Kết Quả

Bot tạo ra:

- **Console Output**: Tiến trình và tóm tắt theo thời gian thực
- **Báo cáo Markdown**: Phân tích chi tiết được lưu dưới dạng `research_report_YYYYMMDD_HHMMSS.md`
- **Tin nhắn Telegram**: Tóm tắt gửi đến chat đã cấu hình
- **File Log**: Log thực thi chi tiết trong `research_agent.log`

## 🛠 Nguồn API

- **arXiv**: Bản in sẵn mở trong các lĩnh vực STEM
- **Semantic Scholar**: Công cụ tìm kiếm học thuật được hỗ trợ bởi AI
- **PubMed**: Tài liệu y sinh học và khoa học sự sống

## 📝 Cấu Trúc Báo Cáo Mẫu

```markdown
# 🔬 BÁO CÁO NGHIÊN CỨU - DD/MM/YYYY

## 📋 Thông tin tổng quan
- Ngày báo cáo: DD/MM/YYYY
- Chủ đề nghiên cứu: chủ đề1, chủ đề2
- Bộ lọc thời gian: YYYY-MM-DD
- Tổng số bài báo: XX

## 🏆 Top Papers Chất Lượng Cao
[Danh sách xếp hạng bài báo với điểm chất lượng]

## 📊 Thống kê
[Phân bố nguồn và phân tích chất lượng]

## 🔍 Xu hướng nghiên cứu
[Từ khóa thịnh hành và insights]
```

## 🤝 Đóng Góp

Chào mừng các đóng góp! Hãy thoải mái gửi Pull Request.

## 📄 Giấy Phép

Dự án này là mã nguồn mở và có sẵn dưới giấy phép MIT.
