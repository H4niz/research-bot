#!/usr/bin/env python3
"""
Unified Research Agent - Tìm kiếm và phân tích tài liệu nghiên cứu tự động
Tích hợp tất cả các tính năng: tìm kiếm đa nguồn, phân tích chất lượng, báo cáo và gửi Telegram

Yêu cầu:
- requests>=2.32.0
- python-telegram-bot>=20.0
"""

import os
import sys
import requests
import json
import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import quote
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import asyncio
from dataclasses import dataclass
import logging

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = "1152734629:AAFyNyy7Y1hc3wQauE5JZLOuKVGUgDdfHZo"
TELEGRAM_CHAT_ID = "-1001445199965"

# Research Configuration
RESEARCH_TOPICS = [
    "multi-agent systems pentest",
    "pentest ai agentic", 
    "threat intelligence agentic",
    "soc automation agentic",
    "ai security testing",
    "autonomous penetration testing"
]

# Quality scoring weights
QUALITY_WEIGHTS = {
    'citation_count': 0.3,
    'venue_quality': 0.2,
    'recency': 0.2,
    'abstract_quality': 0.15,
    'author_reputation': 0.15
}

@dataclass
class PaperMetrics:
    """Metrics để đánh giá chất lượng paper"""
    citation_count: int = 0
    venue_score: float = 0.0
    recency_score: float = 0.0
    abstract_score: float = 0.0
    author_score: float = 0.0
    overall_quality: float = 0.0

class ResearchAgent:
    """Agent tìm kiếm và phân tích tài liệu nghiên cứu"""
    
    def __init__(self):
        self.setup_logging()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'ResearchAgent/1.0 (Educational Research Tool)'
        })
    
    def setup_logging(self):
        """Thiết lập logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('research_agent.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def search_arxiv_papers(self, query: str, max_results: int = 10, 
                           date_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Tìm kiếm papers trên arXiv với filter theo ngày"""
        try:
            search_query = f"search_query=all:{quote(query)}"
            
            # Thêm date filter nếu có
            if date_filter:
                search_query += f"+AND+submittedDate:[{date_filter}+TO+*]"
            
            search_query += f"&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"
            
            url = f"http://export.arxiv.org/api/query?{search_query}"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                papers = []
                
                for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
                    title = entry.find('{http://www.w3.org/2005/Atom}title').text.strip()
                    summary = entry.find('{http://www.w3.org/2005/Atom}summary').text.strip()
                    
                    authors = [author.find('{http://www.w3.org/2005/Atom}name').text 
                              for author in entry.findall('{http://www.w3.org/2005/Atom}author')]
                    
                    published = entry.find('{http://www.w3.org/2005/Atom}published').text
                    updated = entry.find('{http://www.w3.org/2005/Atom}updated').text
                    pdf_url = entry.find('{http://www.w3.org/2005/Atom}id').text
                    
                    # Lấy categories
                    categories = []
                    for category in entry.findall('{http://www.w3.org/2005/Atom}category'):
                        categories.append(category.get('term'))
                    
                    papers.append({
                        'title': title,
                        'authors': authors,
                        'abstract': summary,
                        'published': published,
                        'updated': updated,
                        'url': pdf_url,
                        'categories': categories,
                        'source': 'arXiv'
                    })
                
                self.logger.info(f"Found {len(papers)} papers from arXiv for query: {query}")
                return papers
            else:
                self.logger.error(f"arXiv API error: {response.status_code}")
                return []
                
        except Exception as e:
            self.logger.error(f"Error searching arXiv: {str(e)}")
            return []
    
    def search_semantic_scholar(self, query: str, max_results: int = 10,
                               year_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Tìm kiếm papers qua Semantic Scholar API với filter năm"""
        try:
            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            params = {
                'query': query,
                'limit': max_results,
                'fields': 'title,authors,abstract,year,citationCount,url,venue,publicationDate'
            }
            
            if year_filter:
                params['year'] = year_filter
            
            response = self.session.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                papers = []
                
                for paper in data.get('data', []):
                    authors = [author['name'] for author in paper.get('authors', [])]
                    papers.append({
                        'title': paper.get('title', 'No title'),
                        'authors': authors,
                        'abstract': paper.get('abstract', 'No abstract available'),
                        'year': paper.get('year'),
                        'citation_count': paper.get('citationCount', 0),
                        'venue': paper.get('venue'),
                        'publication_date': paper.get('publicationDate'),
                        'url': paper.get('url'),
                        'source': 'Semantic Scholar'
                    })
                
                self.logger.info(f"Found {len(papers)} papers from Semantic Scholar for query: {query}")
                return papers
            else:
                self.logger.error(f"Semantic Scholar API error: {response.status_code}")
                return []
                
        except Exception as e:
            self.logger.error(f"Error searching Semantic Scholar: {str(e)}")
            return []
    
    def search_pubmed_papers(self, query: str, max_results: int = 10,
                            date_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Tìm kiếm papers y sinh học trên PubMed với filter ngày"""
        try:
            # Tìm kiếm PMIDs
            search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            search_params = {
                'db': 'pubmed',
                'term': query,
                'retmax': max_results,
                'retmode': 'json',
                'sort': 'pub_date'
            }
            
            if date_filter:
                search_params['datetype'] = 'pdat'
                search_params['mindate'] = date_filter
            
            search_response = self.session.get(search_url, params=search_params, timeout=30)
            search_data = search_response.json()
            
            if 'esearchresult' not in search_data or 'idlist' not in search_data['esearchresult']:
                return []
            
            pmids = search_data['esearchresult']['idlist']
            if not pmids:
                return []
            
            # Lấy chi tiết papers
            fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            fetch_params = {
                'db': 'pubmed',
                'id': ','.join(pmids),
                'retmode': 'xml'
            }
            
            fetch_response = self.session.get(fetch_url, params=fetch_params, timeout=30)
            root = ET.fromstring(fetch_response.content)
            
            papers = []
            for article in root.findall('.//PubmedArticle'):
                try:
                    title_elem = article.find('.//ArticleTitle')
                    title = title_elem.text if title_elem is not None else "No title"
                    
                    abstract_elem = article.find('.//AbstractText')
                    abstract = abstract_elem.text if abstract_elem is not None else "No abstract available"
                    
                    authors = []
                    for author in article.findall('.//Author'):
                        last_name = author.find('LastName')
                        first_name = author.find('ForeName')
                        if last_name is not None and first_name is not None:
                            authors.append(f"{first_name.text} {last_name.text}")
                    
                    pmid_elem = article.find('.//PMID')
                    pmid = pmid_elem.text if pmid_elem is not None else ""
                    
                    pub_date = article.find('.//PubDate')
                    year = pub_date.find('Year').text if pub_date and pub_date.find('Year') is not None else "Unknown"
                    
                    papers.append({
                        'title': title,
                        'authors': authors,
                        'abstract': abstract,
                        'pmid': pmid,
                        'year': year,
                        'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        'source': 'PubMed'
                    })
                except Exception as e:
                    continue
            
            self.logger.info(f"Found {len(papers)} papers from PubMed for query: {query}")
            return papers
            
        except Exception as e:
            self.logger.error(f"Error searching PubMed: {str(e)}")
            return []
    
    def calculate_paper_quality(self, paper: Dict[str, Any]) -> PaperMetrics:
        """Tính toán điểm chất lượng của paper"""
        metrics = PaperMetrics()
        
        # Citation count score (0-1)
        citation_count = paper.get('citation_count', 0)
        if citation_count > 0:
            metrics.citation_count = citation_count
            metrics.venue_score = min(1.0, citation_count / 100)  # Normalize to max 100 citations
        
        # Venue quality score
        venue = paper.get('venue', '').lower()
        high_quality_venues = ['nature', 'science', 'ieee', 'acm', 'springer', 'arxiv']
        metrics.venue_score = 0.8 if any(v in venue for v in high_quality_venues) else 0.3
        
        # Recency score (papers from last 2 years get higher score)
        current_year = datetime.now().year
        paper_year = paper.get('year')
        if paper_year:
            year_diff = current_year - int(paper_year)
            metrics.recency_score = max(0, 1.0 - (year_diff / 5))  # Decay over 5 years
        
        # Abstract quality score (based on length and keywords)
        abstract = paper.get('abstract', '')
        if abstract and abstract != 'No abstract available':
            word_count = len(abstract.split())
            metrics.abstract_score = min(1.0, word_count / 200)  # Good abstracts ~200 words
            
            # Bonus for technical keywords
            tech_keywords = ['algorithm', 'method', 'approach', 'framework', 'model', 'system']
            keyword_bonus = sum(1 for kw in tech_keywords if kw in abstract.lower()) * 0.1
            metrics.abstract_score = min(1.0, metrics.abstract_score + keyword_bonus)
        
        # Author reputation score (simplified - based on number of authors)
        author_count = len(paper.get('authors', []))
        metrics.author_score = min(1.0, author_count / 5)  # Good papers often have 3-5 authors
        
        # Calculate overall quality
        metrics.overall_quality = (
            metrics.venue_score * QUALITY_WEIGHTS['citation_count'] +
            metrics.venue_score * QUALITY_WEIGHTS['venue_quality'] +
            metrics.recency_score * QUALITY_WEIGHTS['recency'] +
            metrics.abstract_score * QUALITY_WEIGHTS['abstract_quality'] +
            metrics.author_score * QUALITY_WEIGHTS['author_reputation']
        )
        
        return metrics
    
    def summarize_paper(self, paper: Dict[str, Any]) -> str:
        """Tạo tóm tắt ngắn gọn cho paper"""
        abstract = paper.get('abstract', paper.get('summary', ''))
        if not abstract or abstract == 'No abstract available':
            return "Không có tóm tắt khả dụng."
        
        # Lấy 2 câu đầu tiên hoặc 200 ký tự đầu
        sentences = abstract.split('. ')
        if len(sentences) >= 2:
            summary = '. '.join(sentences[:2]) + '.'
        else:
            summary = abstract[:200] + '...' if len(abstract) > 200 else abstract
        
        return summary
    
    def search_all_sources(self, topics: List[str], date_filter: Optional[str] = None,
                          max_papers_per_source: int = 5) -> List[Dict[str, Any]]:
        """Tìm kiếm từ tất cả các nguồn"""
        all_papers = []
        
        for topic in topics:
            self.logger.info(f"Searching for topic: {topic}")
            
            # Search arXiv
            try:
                arxiv_papers = self.search_arxiv_papers(topic, max_papers_per_source, date_filter)
                all_papers.extend(arxiv_papers)
                time.sleep(1)  # Rate limiting
            except Exception as e:
                self.logger.error(f"Error searching arXiv for {topic}: {e}")
            
            # Search Semantic Scholar
            try:
                year_filter = None
                if date_filter:
                    year_filter = date_filter[:4]  # Extract year from date
                semantic_papers = self.search_semantic_scholar(topic, max_papers_per_source, year_filter)
                all_papers.extend(semantic_papers)
                time.sleep(2)  # Longer delay for rate limiting
            except Exception as e:
                self.logger.error(f"Error searching Semantic Scholar for {topic}: {e}")
            
            # Search PubMed (if relevant to topic)
            if any(kw in topic.lower() for kw in ['security', 'cyber', 'medical', 'health']):
                try:
                    pubmed_papers = self.search_pubmed_papers(topic, max_papers_per_source, date_filter)
                    all_papers.extend(pubmed_papers)
                    time.sleep(1)  # Rate limiting
                except Exception as e:
                    self.logger.error(f"Error searching PubMed for {topic}: {e}")
        
        # Remove duplicates based on title similarity
        unique_papers = self.remove_duplicates(all_papers)
        
        self.logger.info(f"Found {len(unique_papers)} unique papers total")
        return unique_papers
    
    def remove_duplicates(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Loại bỏ papers trùng lặp dựa trên title"""
        seen_titles = set()
        unique_papers = []
        
        for paper in papers:
            title = paper.get('title', '').lower().strip()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_papers.append(paper)
        
        return unique_papers
    
    def analyze_and_rank_papers(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Phân tích và xếp hạng papers theo chất lượng"""
        analyzed_papers = []
        
        for paper in papers:
            metrics = self.calculate_paper_quality(paper)
            paper['quality_metrics'] = metrics
            paper['summary'] = self.summarize_paper(paper)
            paper['quality_score'] = metrics.overall_quality
            analyzed_papers.append(paper)
        
        # Sắp xếp theo chất lượng (cao nhất trước)
        analyzed_papers.sort(key=lambda x: x['quality_score'], reverse=True)
        
        return analyzed_papers
    
    def generate_comprehensive_report(self, papers: List[Dict[str, Any]], 
                                    topics: List[str], date_filter: str = None) -> str:
        """Tạo báo cáo tổng hợp markdown"""
        report_date = datetime.now().strftime('%d/%m/%Y')
        
        report = f"""# 🔬 BÁO CÁO NGHIÊN CỨU TÀI LIỆU - {report_date}

## 📋 Thông Tin Tổng Quan
- **Ngày tạo báo cáo**: {report_date}
- **Chủ đề nghiên cứu**: {', '.join(topics)}
- **Bộ lọc thời gian**: {date_filter if date_filter else 'Không áp dụng'}
- **Tổng số papers**: {len(papers)}

## 🏆 Top Papers Chất Lượng Cao

"""
        
        # Top 10 papers chất lượng cao nhất
        top_papers = papers[:10]
        
        for i, paper in enumerate(top_papers, 1):
            quality_score = paper.get('quality_score', 0)
            quality_level = self.get_quality_level(quality_score)
            
            title = paper.get('title', 'No title')
            authors = ', '.join(paper.get('authors', [])[:3])  # Chỉ hiển thị 3 tác giả đầu
            if len(paper.get('authors', [])) > 3:
                authors += ' et al.'
            
            source = paper.get('source', 'Unknown')
            url = paper.get('url', '#')
            citation_count = paper.get('citation_count', 0)
            year = paper.get('year', 'N/A')
            summary = paper.get('summary', 'Không có tóm tắt')
            
            report += f"""### {i}. {title}

**Tác giả**: {authors}  
**Năm**: {year} | **Nguồn**: {source} | **Trích dẫn**: {citation_count}  
**Chất lượng**: {quality_level} ({quality_score:.2f}/1.0)  
**Link**: [Xem paper]({url})

**Tóm tắt**: {summary}

---

"""
        
        # Thống kê theo nguồn
        source_stats = {}
        quality_stats = {'High': 0, 'Medium': 0, 'Low': 0}
        
        for paper in papers:
            source = paper.get('source', 'Unknown')
            source_stats[source] = source_stats.get(source, 0) + 1
            
            quality_level = self.get_quality_level(paper.get('quality_score', 0))
            quality_stats[quality_level] += 1
        
        report += """## 📊 Thống Kê Tổng Quan

### Phân bố theo nguồn:
"""
        for source, count in source_stats.items():
            report += f"- **{source}**: {count} papers\n"
        
        report += "\n### Phân bố chất lượng:\n"
        for level, count in quality_stats.items():
            emoji = "🟢" if level == "High" else "🟡" if level == "Medium" else "🔴"
            report += f"- {emoji} **{level}**: {count} papers\n"
        
        report += f"""

## 🔍 Xu Hướng Nghiên Cứu

Dựa trên {len(papers)} papers được phân tích, các xu hướng chính bao gồm:

"""
        
        # Phân tích từ khóa chung
        all_abstracts = ' '.join([(paper.get('abstract', '') or '') + ' ' + (paper.get('summary', '') or '') 
                                 for paper in papers])
        keywords = self.extract_trending_keywords(all_abstracts)
        
        for i, (keyword, freq) in enumerate(keywords[:5], 1):
            report += f"{i}. **{keyword.title()}** (xuất hiện {freq} lần)\n"
        
        report += f"""

---
*Báo cáo được tạo tự động bởi Research Agent vào {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}*
"""
        
        return report
    
    def get_quality_level(self, score: float) -> str:
        """Xác định level chất lượng dựa trên điểm số"""
        if score >= 0.7:
            return "High"
        elif score >= 0.4:
            return "Medium"
        else:
            return "Low"
    
    def extract_trending_keywords(self, text: str) -> List[tuple]:
        """Trích xuất từ khóa xu hướng từ text"""
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Lọc stopwords và từ ngắn
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 
                    'with', 'by', 'this', 'that', 'these', 'those', 'is', 'are', 'was', 'were',
                    'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                    'would', 'could', 'should', 'may', 'might', 'can', 'we', 'our', 'study',
                    'research', 'results', 'analysis', 'method', 'approach', 'paper', 'abstract'}
        
        word_freq = {}
        for word in words:
            if len(word) > 3 and word not in stopwords:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        return sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    async def send_telegram_message(self, message: str) -> bool:
        """Gửi message đến Telegram"""
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            
            # Chia message thành chunks nếu quá dài (Telegram limit 4096 chars)
            max_length = 3500  # Leave more buffer for safety
            
            if len(message) <= max_length:
                chunks = [message]
            else:
                chunks = []
                current_chunk = ""
                lines = message.split('\n')
                
                for line in lines:
                    if len(current_chunk) + len(line) + 1 <= max_length:
                        current_chunk += line + '\n'
                    else:
                        if current_chunk:
                            chunks.append(current_chunk)
                        current_chunk = line + '\n'
                
                if current_chunk:
                    chunks.append(current_chunk)
            
            # Chỉ gửi chunk đầu tiên (summary) để tránh spam
            if chunks:
                summary_chunk = chunks[0]
                
                # Nếu chunk đầu quá dài, tạo summary ngắn hơn
                if len(summary_chunk) > max_length:
                    lines = summary_chunk.split('\n')
                    summary_lines = []
                    current_length = 0
                    
                    for line in lines:
                        if current_length + len(line) < max_length - 200:  # Leave space for footer
                            summary_lines.append(line)
                            current_length += len(line)
                        else:
                            break
                    
                    summary_chunk = '\n'.join(summary_lines)
                    summary_chunk += f"\n\n... (Báo cáo đầy đủ có {len(message)} ký tự)\n"
                    summary_chunk += f"📁 Xem file báo cáo để đọc đầy đủ"
                
                data = {
                    'chat_id': TELEGRAM_CHAT_ID,
                    'text': summary_chunk,
                    'parse_mode': 'Markdown',
                    'disable_web_page_preview': True
                }
                
                response = requests.post(url, json=data, timeout=30)
                
                if response.status_code == 200:
                    self.logger.info("Sent Telegram summary message successfully")
                    return True
                else:
                    self.logger.error(f"Failed to send Telegram message: {response.text}")
                    return False
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error sending Telegram message: {str(e)}")
            return False
    
    async def run_research_workflow(self, topics: List[str] = None, 
                                  date_filter: str = None, 
                                  max_papers_per_source: int = 5) -> Dict[str, Any]:
        """Chạy quy trình nghiên cứu hoàn chỉnh"""
        
        if not topics:
            topics = RESEARCH_TOPICS
        
        self.logger.info(f"Starting research workflow for topics: {topics}")
        
        # 1. Tìm kiếm papers từ tất cả nguồn
        print("🔍 Đang tìm kiếm papers từ tất cả nguồn...")
        all_papers = self.search_all_sources(topics, date_filter, max_papers_per_source)
        
        if not all_papers:
            self.logger.warning("No papers found!")
            return {'error': 'No papers found'}
        
        # 2. Phân tích và xếp hạng theo chất lượng
        print("📊 Đang phân tích và xếp hạng papers...")
        analyzed_papers = self.analyze_and_rank_papers(all_papers)
        
        # 3. Tạo báo cáo tổng hợp
        print("📝 Đang tạo báo cáo tổng hợp...")
        report = self.generate_comprehensive_report(analyzed_papers, topics, date_filter)
        
        # 4. Gửi báo cáo qua Telegram
        print("📱 Đang gửi báo cáo qua Telegram...")
        telegram_success = await self.send_telegram_message(report)
        
        # 5. Lưu báo cáo local
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"research_report_{timestamp}.md"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"💾 Báo cáo đã lưu: {filename}")
        except Exception as e:
            self.logger.error(f"Error saving report: {str(e)}")
        
        return {
            'success': True,
            'papers_found': len(analyzed_papers),
            'report_file': filename,
            'telegram_sent': telegram_success,
            'top_papers': analyzed_papers[:5],  # Top 5 papers
            'report_content': report
        }

def main():
    """Hàm main để chạy research agent với date từ tham số"""
    import sys
    
    print("🚀 UNIFIED RESEARCH AGENT")
    print("=" * 50)
    
    # Hiển thị help nếu có tham số help
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print("""
📖 HƯỚNG DẪN SỬ DỤNG:

python3 unified_research_agent.py [DATE]

THAM SỐ:
  DATE    Ngày bắt đầu filter (format: YYYY-MM-DD)
          Ví dụ: 2025-09-01
          Nếu không cung cấp, sẽ sử dụng 30 ngày gần đây

VÍ DỤ:
  python3 unified_research_agent.py                    # 30 ngày gần đây
  python3 unified_research_agent.py 2025-09-01        # Từ 01/09/2025
  python3 unified_research_agent.py 2025-08-15        # Từ 15/08/2025

CHỨC NĂNG:
  - Tìm kiếm papers từ arXiv, Semantic Scholar, PubMed
  - Đánh giá chất lượng và xếp hạng tự động
  - Gửi báo cáo qua Telegram
  - Lưu báo cáo local dạng Markdown

TOPICS ĐÃ CẤU HÌNH:
""")
        for i, topic in enumerate(RESEARCH_TOPICS, 1):
            print(f"  {i}. {topic}")
        return
    
    agent = ResearchAgent()
    
    # Lấy date từ command line argument
    if len(sys.argv) > 1:
        date_input = sys.argv[1]
        try:
            # Validate date format
            datetime.strptime(date_input, '%Y-%m-%d')
            date_filter = date_input
            print(f"📅 Sử dụng date filter từ tham số: {date_filter}")
        except ValueError:
            print(f"❌ Format ngày không hợp lệ: {date_input}")
            print("📝 Sử dụng format: YYYY-MM-DD (ví dụ: 2025-09-01)")
            print("📖 Chạy 'python3 unified_research_agent.py --help' để xem hướng dẫn")
            return
    else:
        # Mặc định: 30 ngày gần đây
        date_filter = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        print(f"📅 Sử dụng date filter mặc định: {date_filter} (30 ngày gần đây)")
    
    print(f"\n🔍 Cấu hình nghiên cứu:")
    print(f"Topics: {len(RESEARCH_TOPICS)} chủ đề đã cấu hình")
    print(f"Date filter: {date_filter}")
    print(f"Max papers per source: 5")
    
    async def run_research():
        result = await agent.run_research_workflow(
            topics=RESEARCH_TOPICS,
            date_filter=date_filter,
            max_papers_per_source=5
        )
        
        if result.get('success'):
            print(f"\n✅ Hoàn thành! Tìm thấy {result['papers_found']} papers")
            print(f"📱 Telegram: {'✅ Sent' if result['telegram_sent'] else '❌ Failed'}")
            print(f"💾 File: {result['report_file']}")
            
            # Hiển thị top 3 papers
            print("\n🏆 Top 3 Papers:")
            for i, paper in enumerate(result['top_papers'][:3], 1):
                print(f"{i}. {paper['title'][:60]}...")
                print(f"   Quality: {paper['quality_score']:.2f} | Source: {paper['source']}")
        else:
            print(f"\n❌ Lỗi: {result.get('error', 'Unknown error')}")
    
    asyncio.run(run_research())

if __name__ == "__main__":
    main()