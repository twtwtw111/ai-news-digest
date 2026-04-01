"""
RSS 订阅源爬虫
解析 Anthropic、OpenAI 等官方博客的 RSS
"""
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from config import RSS_FEEDS, KEYWORDS, HOURS_LOOKBACK


def _fetch_rss(url: str) -> str | None:
    """获取 RSS XML 内容"""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AI-News-Digest/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  [RSS] 获取失败: {url} -> {e}")
        return None


def _parse_date(date_str: str) -> datetime | None:
    """尝试解析各种日期格式"""
    if not date_str:
        return None
    
    # 尝试 RFC 2822 格式
    try:
        return parsedate_to_datetime(date_str)
    except Exception:
        pass
    
    # 尝试 ISO 格式
    for fmt in [
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]:
        try:
            dt = datetime.strptime(date_str, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    return None


def _matches_keywords(text: str, keywords_filter: list[str] | None = None) -> bool:
    """检查文本是否匹配关键词"""
    text_lower = text.lower()
    check_list = keywords_filter if keywords_filter else KEYWORDS
    return any(kw.lower() in text_lower for kw in check_list)


def _strip_html(text: str) -> str:
    """简单去除 HTML 标签"""
    import re
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean[:500]


def fetch_rss() -> list[dict]:
    """
    从配置的 RSS 源抓取最新文章
    """
    print("[RSS] 开始抓取 RSS 订阅源...")
    results = []
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)

    for feed_config in RSS_FEEDS:
        name = feed_config["name"]
        url = feed_config["url"]
        kw_filter = feed_config.get("keywords_filter")

        print(f"  [RSS] 正在获取: {name}")
        xml_content = _fetch_rss(url)
        if not xml_content:
            continue

        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as e:
            print(f"  [RSS] XML 解析失败: {name} -> {e}")
            continue

        # 支持 RSS 2.0 和 Atom 格式
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        
        items = []
        # RSS 2.0
        items.extend(root.findall(".//item"))
        # Atom
        items.extend(root.findall(".//atom:entry", ns))

        for item in items:
            # RSS 2.0 字段
            title = (
                getattr(item.find("title"), "text", None)
                or getattr(item.find("atom:title", ns), "text", None)
                or ""
            )
            link = (
                getattr(item.find("link"), "text", None)
                or (item.find("atom:link", ns) or {}).get("href", "")
                or ""
            )
            # Atom link 是属性
            atom_link = item.find("atom:link", ns)
            if not link and atom_link is not None:
                link = atom_link.get("href", "")
            
            description = (
                getattr(item.find("description"), "text", None)
                or getattr(item.find("atom:summary", ns), "text", None)
                or getattr(item.find("atom:content", ns), "text", None)
                or ""
            )
            pub_date_str = (
                getattr(item.find("pubDate"), "text", None)
                or getattr(item.find("atom:published", ns), "text", None)
                or getattr(item.find("atom:updated", ns), "text", None)
                or ""
            )

            # 解析时间
            pub_date = _parse_date(pub_date_str)
            
            # 时间过滤（如果能解析时间的话）
            if pub_date and pub_date < cutoff_time:
                continue

            # 关键词过滤
            full_text = f"{title} {description}"
            if kw_filter and not _matches_keywords(full_text, kw_filter):
                continue

            snippet = _strip_html(description)

            result = {
                "title": title.strip(),
                "url": link.strip(),
                "source": f"RSS - {name}",
                "time": pub_date.isoformat() if pub_date else pub_date_str,
                "score": 0,
                "snippet": snippet[:200],
                "num_comments": 0,
                "comments_url": "",
            }

            if result["url"] and not any(r["url"] == result["url"] for r in results):
                results.append(result)

    print(f"[RSS] 抓取完成，共 {len(results)} 条")
    return results


if __name__ == "__main__":
    items = fetch_rss()
    for item in items:
        print(f"  [{item['source']}] {item['title']}")
        print(f"    {item['url']}")
