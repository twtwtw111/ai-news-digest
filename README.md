# 🤖 AI News Daily Digest

每日自动抓取 **Claude Code**、**Codex**、**OpenClaw** 的最新新闻和用户使用案例，通过 Claude API 智能提纯后，发送精炼日报到你的邮箱。

## ✨ 特性

- 🆓 完全免费（GitHub Actions + 免费 API 额度）
- 🧠 Claude AI 智能摘要，提取核心信息
- 📧 每日邮件推送，打开即看
- 🔗 每条摘要附带原文链接，感兴趣可深读
- 🏷️ 自动分类：新闻动态 / 用户案例 / 技术更新

## 📦 数据源

| 来源 | 覆盖内容 | 方式 |
|------|----------|------|
| Hacker News | 技术社区热门讨论 | API (免费) |
| Reddit | r/ClaudeAI, r/OpenAI 等社区 | API (免费) |
| Anthropic Blog | Claude 官方动态 | RSS |
| OpenAI Blog | Codex 官方动态 | RSS |
| GitHub | 项目 release、trending | API (免费) |
| Dev.to | 技术博文和用例 | API (免费) |

## 🚀 快速开始

### 1. Fork 本仓库

点击右上角 Fork 按钮。

### 2. 设置 Secrets

在你 Fork 的仓库中，进入 `Settings → Secrets and variables → Actions`，添加以下 Secrets：

| Secret 名称 | 说明 |
|-------------|------|
| `ANTHROPIC_API_KEY` | Anthropic API Key（[获取地址](https://console.anthropic.com/)） |
| `EMAIL_ADDRESS` | 你的 Gmail 地址 |
| `EMAIL_PASSWORD` | Gmail 应用专用密码（非登录密码，[生成方法](https://myaccount.google.com/apppasswords)） |
| `EMAIL_TO` | 接收日报的邮箱（可以和上面相同） |

### 3. 启用 GitHub Actions

进入仓库的 `Actions` 页面，点击 `I understand my workflows, go ahead and enable them`。

### 4. 手动测试

在 Actions 页面选择 `AI News Daily Digest` → `Run workflow` → `Run workflow`，验证是否正常运行。

### 5. 自动运行

配置完成后，每天北京时间早上 8:00 自动运行，你会在邮箱收到当日的 AI 日报。

## ⚙️ 自定义

### 修改关键词

编辑 `config.py` 中的 `KEYWORDS` 列表来调整关注的产品/话题。

### 修改推送时间

编辑 `.github/workflows/daily_digest.yml` 中的 cron 表达式。

### 添加数据源

在 `scrapers/` 目录下新增爬虫模块，并在 `main.py` 中注册即可。

## 📁 项目结构

```
ai-news-digest/
├── .github/workflows/
│   └── daily_digest.yml    # GitHub Actions 定时任务
├── scrapers/
│   ├── __init__.py
│   ├── hackernews.py       # Hacker News 爬虫
│   ├── reddit.py           # Reddit 爬虫
│   ├── rss_feeds.py        # RSS 订阅源爬虫
│   ├── github_tracker.py   # GitHub 项目追踪
│   └── devto.py            # Dev.to 博文爬虫
├── config.py               # 配置文件
├── summarizer.py           # Claude AI 摘要引擎
├── email_sender.py         # 邮件发送模块
├── main.py                 # 主程序入口
└── requirements.txt        # 依赖
```

## 📄 License

MIT
# ai-news-digest
