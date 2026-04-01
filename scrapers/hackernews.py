"""
Hacker News 爬虫
使用官方 API（免费、无需认证）
https://github.com/HackerNews/API
"""
import time
import urllib.request
import json
from datetime import datetime, timezone, timedelta
from config import KEYWORDS, MAX_ITEMS_PER_SOURCE, HOURS_LOOKBACK


def _api_get(url: str) -> dict | list | None:
    """简单的 HTTP GET 请求"""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AI-News-Digest/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [HN] 请求失败: {url} -> {e}")
        return None


def _matches_keywords(text: str) -> bool:
    """检查文本是否包含关注的关键词"""
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in KEYWORDS)


def fetch_hackernews() -> list[dict]:
    """
    从 Hacker News 抓取与关键词相关的最新帖子
    返回格式: [{"title": ..., "url": ..., "source": ..., "time": ..., "score": ..., "comments_url": ...}]
    """
    print("[HN] 开始抓取 Hacker News...")
    results = []
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)

    # 搜索 Algolia HN Search API（免费）
    for keyword in KEYWORDS[:6]:  # 限制关键词数量避免太多请求
        search_url = (
            f"https://hn.algolia.com/api/v1/search_by_date?"
            f"query={urllib.parse.quote(keyword)}"
            f"&tags=story"
            f"&numericFilters=created_at_i>{int(cutoff_time.timestamp())}"
            f"&hitsPerPage={MAX_ITEMS_PER_SOURCE}"
        )
        data = _api_get(search_url)
        if not data or "hits" not in data:
            continue

        for hit in data["hits"]:
            title = hit.get("title", "")
            url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
            
            item = {
                "title": title,
                "url": url,
                "source": "Hacker News",
                "time": hit.get("created_at", ""),
                "score": hit.get("points", 0),
                "comments_url": f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
                "snippet": "",
                "num_comments": hit.get("num_comments", 0),
            }
            
            # 去重
            if not any(r["url"] == url for r in results):
                results.append(item)

        time.sleep(0.5)  # 友好请求间隔

    # 按分数排序
    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    results = results[:MAX_ITEMS_PER_SOURCE]

    print(f"[HN] 抓取完成，共 {len(results)} 条")
    return results


if __name__ == "__main__":
    import urllib.parse
    items = fetch_hackernews()
    for item in items:
        print(f"  [{item['score']}⬆] {item['title']}")
        print(f"    {item['url']}")
