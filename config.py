"""
AI News Daily Digest - 配置文件
根据你的需求修改以下配置
"""
import os

# ============================================================
# 🔑 关注的产品/关键词（用于搜索和过滤）
# ============================================================
KEYWORDS = [
    # Claude Code 相关
    "Claude Code",
    "claude-code",
    "Anthropic Claude Code",
    
    # Codex 相关
    "OpenAI Codex",
    "codex CLI",
    "codex open source",
    
    # OpenClaw 相关
    "OpenClaw",
    "open claw",
    
    # 通用 AI 编程工具
    "AI coding assistant",
    "AI code generation",
]

# 用于分类的标签
CATEGORIES = {
    "news": "📰 新闻动态",
    "use_case": "💡 用户案例",
    "release": "🚀 版本更新",
    "tutorial": "📖 教程指南",
    "discussion": "💬 社区讨论",
}

# ============================================================
# 📡 数据源配置
# ============================================================

# RSS 订阅源
RSS_FEEDS = [
    {
        "name": "Anthropic Blog",
        "url": "https://www.anthropic.com/rss.xml",
        "keywords_filter": ["claude", "code", "coding", "developer"],
    },
    {
        "name": "OpenAI Blog",
        "url": "https://openai.com/blog/rss.xml",
        "keywords_filter": ["codex", "code", "developer", "api"],
    },
]

# Reddit 子版块
REDDIT_SUBREDDITS = [
    "ClaudeAI",
    "OpenAI",
    "ChatGPT",
    "LocalLLaMA",
    "MachineLearning",
]

# GitHub 仓库追踪
GITHUB_REPOS = [
    "anthropics/claude-code",
    "openai/codex",
    # 如果 OpenClaw 有 GitHub 仓库，添加在这里
]

# GitHub 搜索关键词
GITHUB_SEARCH_KEYWORDS = [
    "claude code",
    "openai codex",
    "openclaw",
]

# Dev.to 标签
DEVTO_TAGS = [
    "claude",
    "anthropic",
    "openai",
    "codex",
    "ai",
]

# ============================================================
# 🤖 Claude API 配置
# ============================================================
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-20250514"
MAX_TOKENS = 4096

# ============================================================
# 📧 邮件配置
# ============================================================
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
EMAIL_TO = os.getenv("EMAIL_TO", "")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# ============================================================
# ⚙️ 其他配置
# ============================================================
# 每个数据源最多抓取的条目数
MAX_ITEMS_PER_SOURCE = 20

# 只抓取最近 N 小时内的内容（默认 28 小时，留一些余量）
HOURS_LOOKBACK = 28

# 日报语言
DIGEST_LANGUAGE = "zh-CN"  # zh-CN 中文 / en 英文
