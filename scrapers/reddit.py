"""
Reddit 爬虫
使用 Reddit 公开 JSON API（无需认证，有速率限制）
"""
import time
import urllib.request
import json
from datetime import datetime, timezone, timedelta
from config import KEYWORDS, REDDIT_SUBREDDITS, MAX_ITEMS_PER_SOURCE, HOURS_LOOKBACK


def _api_get(url: str) -> dict | None:
    """简单的 HTTP GET 请求"""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "AI-News-Digest/1.0 (Educational Project)",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [Reddit] 请求失败: {url} -> {e}")
        return None


def _matches_keywords(text: str) -> bool:
    """检查文本是否包含关注的关键词"""
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in KEYWORDS)


def fetch_reddit() -> list[dict]:
    """
    从 Reddit 相关子版块抓取最新帖子
    """
    print("[Reddit] 开始抓取 Reddit...")
    results = []
    cutoff_ts = (datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)).timestamp()

    for subreddit in REDDIT_SUBREDDITS:
        url = f"https://www.reddit.com/r/{subreddit}/new.json?limit=50"
        data = _api_get(url)
        if not data or "data" not in data:
            continue

        for post in data["data"].get("children", []):
            pd = post.get("data", {})
            created = pd.get("created_utc", 0)
            
            # 跳过太旧的帖子
            if created < cutoff_ts:
                continue

            title = pd.get("title", "")
            selftext = pd.get("selftext", "")[:500]

            # 关键词过滤
            if not _matches_keywords(f"{title} {selftext}"):
                continue

            permalink = pd.get("permalink", "")
            item = {
                "title": title,
                "url": f"https://www.reddit.com{permalink}" if permalink else "",
                "source": f"Reddit r/{subreddit}",
                "time": datetime.fromtimestamp(created, tz=timezone.utc).isoformat(),
                "score": pd.get("score", 0),
                "snippet": selftext[:200] + "..." if len(selftext) > 200 else selftext,
                "num_comments": pd.get("num_comments", 0),
                "comments_url": f"https://www.reddit.com{permalink}",
            }

            # 去重
            if not any(r["url"] == item["url"] for r in results):
                results.append(item)

        time.sleep(2)  # Reddit 需要更长的请求间隔

    # 按分数排序
    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    results = results[:MAX_ITEMS_PER_SOURCE]

    print(f"[Reddit] 抓取完成，共 {len(results)} 条")
    return results


# 备选：通过搜索 API 获取
def fetch_reddit_search() -> list[dict]:
    """
    使用 Reddit 搜索 API 按关键词搜索
    作为 subreddit 浏览的补充
    """
    print("[Reddit Search] 开始搜索...")
    results = []
    
    search_terms = ["Claude Code", "OpenAI Codex", "OpenClaw"]
    
    for term in search_terms:
        encoded = urllib.parse.quote(term)
        url = f"https://www.reddit.com/search.json?q={encoded}&sort=new&t=day&limit=20"
        data = _api_get(url)
        if not data or "data" not in data:
            continue

        for post in data["data"].get("children", []):
            pd = post.get("data", {})
            title = pd.get("title", "")
            permalink = pd.get("permalink", "")
            selftext = pd.get("selftext", "")[:500]

            item = {
                "title": title,
                "url": f"https://www.reddit.com{permalink}" if permalink else "",
                "source": f"Reddit Search ({term})",
                "time": datetime.fromtimestamp(
                    pd.get("created_utc", 0), tz=timezone.utc
                ).isoformat(),
                "score": pd.get("score", 0),
                "snippet": selftext[:200] + "..." if len(selftext) > 200 else selftext,
                "num_comments": pd.get("num_comments", 0),
                "comments_url": f"https://www.reddit.com{permalink}",
            }

            if not any(r["url"] == item["url"] for r in results):
                results.append(item)

        time.sleep(2)

    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    print(f"[Reddit Search] 搜索完成，共 {len(results)} 条")
    return results


if __name__ == "__main__":
    import urllib.parse
    items = fetch_reddit()
    for item in items:
        print(f"  [{item['score']}⬆] {item['title']}")
        print(f"    {item['source']} | {item['url']}")
