#!/bin/bash
# Simple wrapper script để chạy Research Agent

echo "🚀 Research Agent Wrapper Script"
echo "================================="

# Kích hoạt virtual environment
cd /mnt/mas/examples
source research_env/bin/activate

echo ""
echo "📋 Các lệnh có sẵn:"
echo "1. Chạy với date mặc định (30 ngày gần đây)"
echo "2. Chạy với date cụ thể"
echo "3. Xem help"
echo ""

read -p "Chọn option (1-3): " choice

case $choice in
    1)
        echo "🔍 Chạy với date mặc định..."
        python3 unified_research_agent.py
        ;;
    2)
        read -p "Nhập date (YYYY-MM-DD): " date_input
        echo "🔍 Chạy với date: $date_input"
        python3 unified_research_agent.py "$date_input"
        ;;
    3)
        python3 unified_research_agent.py --help
        ;;
    *)
        echo "❌ Lựa chọn không hợp lệ"
        ;;
esac