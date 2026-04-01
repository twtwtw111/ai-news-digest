"""
GitHub 项目追踪
监控仓库 release、issue 活动，以及相关的 trending 项目
使用 GitHub REST API（无需认证也有 60 次/小时的额度）
"""
import time
import urllib.request
import urllib.parse
import json
from datetime import datetime, timezone, timedelta
from config import GITHUB_REPOS, GITHUB_SEARCH_KEYWORDS, MAX_ITEMS_PER_SOURCE, HOURS_LOOKBACK
import os


def _api_get(url: str) -> dict | list | None:
    """GitHub API GET 请求"""
    headers = {
        "User-Agent": "AI-News-Digest/1.0",
        "Accept": "application/vnd.github.v3+json",
    }
    # 如果有 token 就用，没有也能跑（限流更低）
    token = os.getenv("GITHUB_TOKEN", "")
    if token:
        headers["Authorization"] = f"token {token}"

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"  [GitHub] 请求失败: {url} -> {e}")
        return None


def _fetch_releases(repo: str) -> list[dict]:
    """获取仓库最新 release"""
    url = f"https://api.github.com/repos/{repo}/releases?per_page=5"
    data = _api_get(url)
    if not data or not isinstance(data, list):
        return []

    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)
    results = []

    for release in data:
        published = release.get("published_at", "")
        if published:
            try:
                pub_dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
                if pub_dt < cutoff:
                    continue
            except ValueError:
                pass

        results.append({
            "title": f"[Release] {repo}: {release.get('name', release.get('tag_name', 'N/A'))}",
            "url": release.get("html_url", ""),
            "source": f"GitHub Release - {repo}",
            "time": published,
            "score": 0,
            "snippet": (release.get("body", "") or "")[:200],
            "num_comments": 0,
            "comments_url": "",
        })

    return results


def _fetch_issues_and_discussions(repo: str) -> list[dict]:
    """获取仓库最近的 issue 和 PR（热门讨论）"""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)
    since = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")

    url = f"https://api.github.com/repos/{repo}/issues?state=all&sort=updated&since={since}&per_page=10"
    data = _api_get(url)
    if not data or not isinstance(data, list):
        return []

    results = []
    for issue in data:
        is_pr = "pull_request" in issue
        prefix = "PR" if is_pr else "Issue"

        results.append({
            "title": f"[{prefix}] {repo}: {issue.get('title', '')}",
            "url": issue.get("html_url", ""),
            "source": f"GitHub {prefix} - {repo}",
            "time": issue.get("updated_at", ""),
            "score": issue.get("reactions", {}).get("total_count", 0) if isinstance(issue.get("reactions"), dict) else 0,
            "snippet": (issue.get("body", "") or "")[:200],
            "num_comments": issue.get("comments", 0),
            "comments_url": issue.get("html_url", ""),
        })

    return results


def _search_repos() -> list[dict]:
    """搜索新的相关仓库"""
    results = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK * 3)  # 搜索范围稍宽
    since_date = cutoff.strftime("%Y-%m-%d")

    for keyword in GITHUB_SEARCH_KEYWORDS:
        encoded = urllib.parse.quote(keyword)
        url = (
            f"https://api.github.com/search/repositories?"
            f"q={encoded}+created:>{since_date}"
            f"&sort=stars&order=desc&per_page=5"
        )
        data = _api_get(url)
        if not data or "items" not in data:
            continue

        for repo in data["items"]:
            results.append({
                "title": f"[New Repo] {repo.get('full_name', '')}: {repo.get('description', '') or 'No description'}",
                "url": repo.get("html_url", ""),
                "source": f"GitHub Trending",
                "time": repo.get("created_at", ""),
                "score": repo.get("stargazers_count", 0),
                "snippet": (repo.get("description", "") or "")[:200],
                "num_comments": repo.get("open_issues_count", 0),
                "comments_url": repo.get("html_url", ""),
            })

        time.sleep(1)

    return results


def fetch_github() -> list[dict]:
    """
    汇总所有 GitHub 数据源
    """
    print("[GitHub] 开始抓取 GitHub...")
    all_results = []

    # 1. 追踪仓库的 release
    for repo in GITHUB_REPOS:
        print(f"  [GitHub] 检查 release: {repo}")
        all_results.extend(_fetch_releases(repo))
        time.sleep(0.5)

    # 2. 追踪仓库的 issue/PR
    for repo in GITHUB_REPOS:
        print(f"  [GitHub] 检查 issues: {repo}")
        all_results.extend(_fetch_issues_and_discussions(repo))
        time.sleep(0.5)

    # 3. 搜索新仓库
    print("  [GitHub] 搜索新仓库...")
    all_results.extend(_search_repos())

    # 去重
    seen_urls = set()
    unique_results = []
    for r in all_results:
        if r["url"] and r["url"] not in seen_urls:
            seen_urls.add(r["url"])
            unique_results.append(r)

    unique_results.sort(key=lambda x: x.get("score", 0), reverse=True)
    unique_results = unique_results[:MAX_ITEMS_PER_SOURCE]

    print(f"[GitHub] 抓取完成，共 {len(unique_results)} 条")
    return unique_results


if __name__ == "__main__":
    items = fetch_github()
    for item in items:
        print(f"  [{item['score']}⭐] {item['title']}")
        print(f"    {item['url']}")
