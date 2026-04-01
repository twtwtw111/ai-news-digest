"""
Dev.to 博文爬虫
使用 Dev.to 公开 API（免费、无需认证）
抓取技术博文和用户案例
"""
import time
import urllib.request
import urllib.parse
import json
from datetime import datetime, timezone, timedelta
from config import DEVTO_TAGS, KEYWORDS, MAX_ITEMS_PER_SOURCE, HOURS_LOOKBACK


def _api_get(url: str) -> list | dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AI-News-Digest/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [Dev.to] 请求失败: {url} -> {e}")
        return None


def _matches_keywords(text: str) -> bool:
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in KEYWORDS)


def fetch_devto() -> list[dict]:
    """
    从 Dev.to 抓取相关技术博文
    """
    print("[Dev.to] 开始抓取 Dev.to...")
    results = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)

    # 方法 1：按标签搜索
    for tag in DEVTO_TAGS:
        url = f"https://dev.to/api/articles?tag={tag}&top=1&per_page=15"
        data = _api_get(url)
        if not data or not isinstance(data, list):
            continue

        for article in data:
            title = article.get("title", "")
            description = article.get("description", "")

            # 关键词过滤
            if not _matches_keywords(f"{title} {description} {' '.join(article.get('tag_list', []))}"):
                continue

            # 时间过滤
            pub_str = article.get("published_at", "")
            if pub_str:
                try:
                    pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                    if pub_dt < cutoff:
                        continue
                except ValueError:
                    pass

            item = {
                "title": title,
                "url": article.get("url", ""),
                "source": "Dev.to",
                "time": pub_str,
                "score": article.get("positive_reactions_count", 0),
                "snippet": description[:200] if description else "",
                "num_comments": article.get("comments_count", 0),
                "comments_url": article.get("url", ""),
            }

            if item["url"] and not any(r["url"] == item["url"] for r in results):
                results.append(item)

        time.sleep(0.5)

    # 方法 2：直接搜索关键词
    search_terms = ["Claude Code", "Codex", "OpenClaw"]
    for term in search_terms:
        encoded = urllib.parse.quote(term)
        url = f"https://dev.to/api/articles?per_page=10&top=7"
        # Dev.to 的搜索需要用不同的端点
        search_url = f"https://dev.to/search/feed_content?per_page=10&page=0&search_fields={encoded}&class_name=Article"
        
        # 用主 API 作为后备
        data = _api_get(url)
        if not data or not isinstance(data, list):
            continue

        for article in data:
            title = article.get("title", "")
            description = article.get("description", "")
            
            if not _matches_keywords(f"{title} {description}"):
                continue

            pub_str = article.get("published_at", "")

            item = {
                "title": title,
                "url": article.get("url", ""),
                "source": "Dev.to",
                "time": pub_str,
                "score": article.get("positive_reactions_count", 0),
                "snippet": description[:200] if description else "",
                "num_comments": article.get("comments_count", 0),
                "comments_url": article.get("url", ""),
            }

            if item["url"] and not any(r["url"] == item["url"] for r in results):
                results.append(item)

        time.sleep(0.5)

    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    results = results[:MAX_ITEMS_PER_SOURCE]

    print(f"[Dev.to] 抓取完成，共 {len(results)} 条")
    return results


if __name__ == "__main__":
    items = fetch_devto()
    for item in items:
        print(f"  [{item['score']}❤] {item['title']}")
        print(f"    {item['url']}")
