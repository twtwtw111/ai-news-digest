"""
Claude AI 智能摘要引擎
将抓取到的原始内容通过 Claude API 提纯为精炼日报
"""
import urllib.request
import json
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, MAX_TOKENS, CATEGORIES, DIGEST_LANGUAGE


def _call_claude(prompt: str, system: str = "") -> str:
    """调用 Claude API"""
    if not ANTHROPIC_API_KEY:
        print("[Summarizer] ⚠️ 未设置 ANTHROPIC_API_KEY，跳过 AI 摘要")
        return ""

    payload = {
        "model": CLAUDE_MODEL,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        payload["system"] = system

    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode())
            # 提取文本内容
            content_blocks = result.get("content", [])
            texts = [b.get("text", "") for b in content_blocks if b.get("type") == "text"]
            return "\n".join(texts)
    except Exception as e:
        print(f"[Summarizer] Claude API 调用失败: {e}")
        return ""


def summarize_items(items: list[dict]) -> str:
    """
    将所有抓取到的条目发送给 Claude，生成结构化的中文日报
    """
    if not items:
        return _generate_empty_report()

    print(f"[Summarizer] 正在用 Claude 对 {len(items)} 条内容进行智能摘要...")

    # 构建原始内容列表
    items_text = ""
    for i, item in enumerate(items, 1):
        items_text += f"""
---
[{i}] 标题: {item['title']}
来源: {item['source']}
链接: {item['url']}
热度: {item.get('score', 0)} | 评论: {item.get('num_comments', 0)}
摘要: {item.get('snippet', '无')}
---
"""

    lang = "中文" if DIGEST_LANGUAGE == "zh-CN" else "English"
    categories_str = "\n".join(f"- {v}" for v in CATEGORIES.values())

    system_prompt = f"""你是一位专业的 AI 技术新闻编辑。你的任务是将原始的新闻条目提纯为一份精炼的每日简报。

要求：
1. 语言：{lang}
2. 对每条有价值的内容：
   - 归类到以下类别之一：
{categories_str}
   - 用 1-2 句话概括核心信息（要提纯，不要简单复述标题）
   - 如果是用户案例，提炼出「谁用了什么工具做了什么事，效果如何」
   - 标注原文链接
3. 过滤掉：
   - 重复的内容（只保留质量最高的一条）
   - 低质量/不相关的内容
   - 纯广告或垃圾信息
4. 按类别分组输出
5. 在开头写一段 2-3 句话的「今日要点」总结
6. 输出格式为 HTML（用于邮件），但不要包含 <html>/<body> 标签

请确保输出的 HTML 样式简洁美观，适合在邮件中阅读。使用内联样式。"""

    user_prompt = f"""以下是今天抓取到的 {len(items)} 条原始内容，请提纯为每日简报：

{items_text}

请按要求生成 HTML 格式的日报。"""

    result = _call_claude(user_prompt, system_prompt)

    if not result:
        print("[Summarizer] AI 摘要失败，使用降级方案")
        return _generate_fallback_report(items)

    print("[Summarizer] ✅ 摘要生成完成")
    return result


def _generate_empty_report() -> str:
    """没有抓到任何内容时的报告"""
    return """
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
    <h2 style="color: #6b7280;">📭 今日暂无相关新内容</h2>
    <p style="color: #9ca3af;">
        在过去 24 小时内，未检测到与 Claude Code、Codex、OpenClaw 相关的新内容。
        这可能是因为今天是周末或者暂时没有新的动态。明天继续关注！
    </p>
</div>
"""


def _generate_fallback_report(items: list[dict]) -> str:
    """
    降级方案：当 Claude API 不可用时，生成简单的列表报告
    """
    html_items = ""
    for item in items[:15]:  # 最多显示 15 条
        score_badge = f'<span style="color: #ef4444;">🔥 {item.get("score", 0)}</span>' if item.get("score", 0) > 10 else ""
        html_items += f"""
        <div style="padding: 12px 0; border-bottom: 1px solid #e5e7eb;">
            <a href="{item['url']}" style="color: #2563eb; text-decoration: none; font-weight: 500;">
                {item['title']}
            </a>
            <div style="color: #6b7280; font-size: 13px; margin-top: 4px;">
                {item['source']} {score_badge}
            </div>
            {f'<div style="color: #4b5563; font-size: 13px; margin-top: 4px;">{item["snippet"]}</div>' if item.get("snippet") else ""}
        </div>
"""

    return f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: #fef3c7; padding: 12px; border-radius: 8px; margin-bottom: 20px;">
        <p style="margin: 0; color: #92400e;">⚠️ AI 摘要暂不可用，以下为原始抓取结果</p>
    </div>
    <h2 style="color: #111827;">📋 今日抓取结果（{len(items)} 条）</h2>
    {html_items}
</div>
"""


if __name__ == "__main__":
    # 测试用
    test_items = [
        {
            "title": "Claude Code now supports multi-file editing",
            "url": "https://example.com/1",
            "source": "Hacker News",
            "score": 150,
            "snippet": "Anthropic released a new update...",
            "num_comments": 45,
        },
        {
            "title": "I built a full app with Claude Code in 2 hours",
            "url": "https://example.com/2",
            "source": "Reddit r/ClaudeAI",
            "score": 89,
            "snippet": "Here's my experience building...",
            "num_comments": 23,
        },
    ]
    result = summarize_items(test_items)
    print(result)
