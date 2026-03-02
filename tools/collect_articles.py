import urllib.request
import json
import logging
from datetime import datetime, timezone
import os

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 配置常量
HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
# 获取最新故事列表（前100个），以防太多 API 请求
MAX_STORIES = 30
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
OUTPUT_FILE = os.path.join(DATA_DIR, "articles.json")

def fetch_json(url):
    """通用的基于 urllib 的 JSON 获取函数"""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None

def get_latest_stories():
    """获取 HN 最新故事 ID 列表"""
    url = f"{HN_API_BASE}/newstories.json"
    stories = fetch_json(url)
    return stories[:MAX_STORIES] if stories else []

def get_story_details(story_id):
    """获取单个故事的详情"""
    url = f"{HN_API_BASE}/item/{story_id}.json"
    return fetch_json(url)

def collect_articles():
    """收集前 24 小时的文章并转换为 Payload 格式"""
    logger.info("Starting article collection from HackerNews API...")
    story_ids = get_latest_stories()
    if not story_ids:
        logger.error("No stories retrieved. Aborting.")
        return

    articles = []
    current_time = datetime.now(timezone.utc).timestamp()
    twenty_four_hours_ago = current_time - (24 * 3600)

    for sid in story_ids:
        item = get_story_details(sid)
        if not item:
            continue
        
        # 仅包含新闻类，并且必须有 url，且在24小时内
        if item.get('type') == 'story' and item.get('url') and item.get('time', 0) >= twenty_four_hours_ago:
            
            # 将 Unix 时间戳转换为 ISO 8601 格式
            published_at = datetime.fromtimestamp(item['time'], tz=timezone.utc).isoformat()
            
            # 提取数字ID用于生成 1-1000 之间的图片下标，因为 /id/ 比 /seed/ 响应快很多且更稳定
            image_id = int(item.get('id', 0)) % 1000
            
            article = {
                "id": str(item.get('id')),
                "title": item.get('title'),
                "url": item.get('url'),
                "publisher": "HackerNews",
                "published_at": published_at,
                "summary": item.get('text', '暂无内容摘要。'),
                "image_url": f"https://picsum.photos/id/{image_id}/800/600" # 使用固定图库ID以提高加载速度
            }
            articles.append(article)
            logger.info(f"Processed: {article['title']}")

    # 确保存储目录存在
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # 写入 JSON Payload
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    
    logger.info(f"Successfully collected {len(articles)} articles and saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    collect_articles()
