import modal
import urllib.request
import json
import logging
from datetime import datetime, timezone
import os

# --- 配置与日志 ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
MAX_STORIES = 30 # 考虑到 API 限流和前端展示，单次获取少量

# --- Modal App 定义 ---
app = modal.App("tech-pulse-news-scraper")

# 环境依赖镜像 (采集需要基础库，暴露 Web 接口需要 fastapi)
image = modal.Image.debian_slim().pip_install("fastapi")

# 使用 Modal Dict 进行云端的轻量键值对持久化存储
articles_dict = modal.Dict.from_name("tech-pulse-articles-dict", create_if_missing=True)

def fetch_json(url):
    """通用的 JSON 数据请求函数"""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None

@app.function(schedule=modal.Period(days=1))
def collect_articles_job():
    """
    Cron Job: 运行于云端机器，每 24 小时触发抓取
    """
    logger.info("Starting article collection from HackerNews API on Modal...")
    story_ids = fetch_json(f"{HN_API_BASE}/newstories.json")
    if not story_ids:
        logger.error("No stories retrieved. Aborting.")
        return
    
    articles = []
    current_time = datetime.now(timezone.utc).timestamp()
    twenty_four_hours_ago = current_time - (24 * 3600)

    for sid in story_ids[:MAX_STORIES]:
        item = fetch_json(f"{HN_API_BASE}/item/{sid}.json")
        if not item: 
            continue
        
        # 验证文章合法性：是在24小时内的新闻
        if item.get('type') == 'story' and item.get('url') and item.get('time', 0) >= twenty_four_hours_ago:
            published_at = datetime.fromtimestamp(item['time'], tz=timezone.utc).isoformat()
            image_id = int(item.get('id', 0)) % 1000
            
            article = {
                "id": str(item.get('id')),
                "title": item.get('title'),
                "url": item.get('url'),
                "publisher": "HackerNews",
                "published_at": published_at,
                "summary": item.get('text', '暂无内容摘要。'),
                "image_url": f"https://picsum.photos/id/{image_id}/800/600"
            }
            articles.append(article)
    
    # 将梳理好的 Payload 覆盖写入 Modal Dict
    if articles:
        articles_dict["latest"] = articles
        logger.info(f"Successfully collected {len(articles)} articles and saved to Modal Dict.")


@app.function(image=image)
@modal.fastapi_endpoint(method="GET")
def get_articles_api():
    """
    Web API: 供前端直接获取 Payload JSON
    """
    from fastapi.responses import JSONResponse
    
    # 从持久化的 Dict 中取出 "latest"
    data = articles_dict.get("latest", [])
    
    # 必须添加 CORS 头部！否则前端 localhost 请求将因为同源策略被浏览器拦截
    return JSONResponse(
        content=data,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*"
        }
    )

@app.local_entrypoint()
def main():
    """测试入口点"""
    print("Testing collection job locally...")
    collect_articles_job.remote()
    print("Job completed! To deploy fully, run: modal deploy tools/modal_main.py")
