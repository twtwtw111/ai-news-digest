#!/usr/bin/env python3
"""
AI News Daily Digest - 主程序
每日自动抓取、提纯、推送 AI 编程工具新闻
"""
import sys
import time
from datetime import datetime, timezone, timedelta

from scrapers import fetch_hackernews, fetch_reddit, fetch_rss, fetch_github, fetch_devto
from summarizer import summarize_items
from email_sender import send_email


def collect_all_items() -> list[dict]:
    """
    从所有数据源收集内容
    每个爬虫独立运行，单个失败不影响整体
    """
    all_items = []
    
    scrapers = [
        ("Hacker News", fetch_hackernews),
        ("Reddit", fetch_reddit),
        ("RSS Feeds", fetch_rss),
        ("GitHub", fetch_github),
        ("Dev.to", fetch_devto),
    ]

    for name, scraper_func in scrapers:
        try:
            items = scraper_func()
            all_items.extend(items)
            print(f"  ✅ {name}: {len(items)} 条")
        except Exception as e:
            print(f"  ❌ {name} 抓取失败: {e}")
            # 继续下一个爬虫
            continue
        
        time.sleep(1)  # 爬虫之间的间隔

    # 全局去重（按 URL）
    seen_urls = set()
    unique_items = []
    for item in all_items:
        url = item.get("url", "")
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_items.append(item)

    # 按热度排序
    unique_items.sort(key=lambda x: x.get("score", 0), reverse=True)

    return unique_items


def run(test_email: bool = False):
    """
    主运行流程
    """
    beijing_now = datetime.now(timezone.utc) + timedelta(hours=8)
    print("=" * 60)
    print(f"🤖 AI News Daily Digest")
    print(f"📅 {beijing_now.strftime('%Y-%m-%d %H:%M:%S')} (北京时间)")
    print("=" * 60)

    if test_email:
        print("\n📧 发送测试邮件...")
        from email_sender import send_test_email
        send_test_email()
        return

    # Step 1: 数据采集
    print("\n📡 Step 1: 数据采集")
    print("-" * 40)
    items = collect_all_items()
    print(f"\n📊 共采集到 {len(items)} 条不重复内容")

    if not items:
        print("⚠️ 未抓取到任何内容，发送空报告")

    # Step 2: AI 摘要提纯
    print("\n🧠 Step 2: AI 智能摘要")
    print("-" * 40)
    html_report = summarize_items(items)

    # Step 3: 发送邮件
    print("\n📧 Step 3: 发送邮件")
    print("-" * 40)
    success = send_email(html_report)

    # 完成
    print("\n" + "=" * 60)
    if success:
        print("✅ 日报生成并发送完毕！")
    else:
        print("⚠️ 日报已生成，但邮件发送失败，请检查配置")
    print("=" * 60)


if __name__ == "__main__":
    # 支持命令行参数
    if "--test-email" in sys.argv:
        run(test_email=True)
    else:
        run()
