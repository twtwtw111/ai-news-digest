"""
邮件发送模块
通过 Gmail SMTP 发送 HTML 格式的日报邮件
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timezone, timedelta
from config import EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_TO, SMTP_SERVER, SMTP_PORT


def _get_today_str() -> str:
    """获取今天的日期字符串（北京时间）"""
    utc_now = datetime.now(timezone.utc)
    beijing = utc_now + timedelta(hours=8)
    return beijing.strftime("%Y-%m-%d %A")


def _wrap_html(body_content: str) -> str:
    """将日报内容包装成完整的 HTML 邮件"""
    today = _get_today_str()
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; background-color: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <div style="max-width: 640px; margin: 0 auto; padding: 20px;">
        <!-- Header -->
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px 12px 0 0; padding: 24px; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 22px;">🤖 AI News Daily Digest</h1>
            <p style="color: rgba(255,255,255,0.85); margin: 8px 0 0; font-size: 14px;">{today}</p>
        </div>
        
        <!-- Content -->
        <div style="background: white; padding: 24px; border-radius: 0 0 12px 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);">
            {body_content}
        </div>
        
        <!-- Footer -->
        <div style="text-align: center; padding: 16px; color: #9ca3af; font-size: 12px;">
            <p>由 AI News Daily Digest 自动生成并发送</p>
            <p>数据来源：Hacker News · Reddit · GitHub · Dev.to · RSS</p>
            <p style="margin-top: 8px;">
                <a href="https://github.com" style="color: #6b7280;">管理订阅</a> · 
                <a href="https://github.com" style="color: #6b7280;">查看源码</a>
            </p>
        </div>
    </div>
</body>
</html>"""


def send_email(html_content: str) -> bool:
    """
    发送 HTML 邮件
    
    Args:
        html_content: 日报的 HTML 内容（body 部分）
    
    Returns:
        bool: 是否发送成功
    """
    if not all([EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_TO]):
        print("[Email] ⚠️ 邮件配置不完整，跳过发送")
        print(f"  EMAIL_ADDRESS: {'✅' if EMAIL_ADDRESS else '❌ 未设置'}")
        print(f"  EMAIL_PASSWORD: {'✅' if EMAIL_PASSWORD else '❌ 未设置'}")
        print(f"  EMAIL_TO: {'✅' if EMAIL_TO else '❌ 未设置'}")
        return False

    today = _get_today_str()
    subject = f"🤖 AI 日报 - {today} | Claude Code · Codex · OpenClaw"

    # 构建邮件
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"AI News Digest <{EMAIL_ADDRESS}>"
    msg["To"] = EMAIL_TO

    # 纯文本版本（备用）
    text_part = MIMEText("请使用支持 HTML 的邮件客户端查看本邮件。", "plain", "utf-8")
    msg.attach(text_part)

    # HTML 版本
    full_html = _wrap_html(html_content)
    html_part = MIMEText(full_html, "html", "utf-8")
    msg.attach(html_part)

    # 发送
    try:
        print(f"[Email] 正在发送邮件到 {EMAIL_TO}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, EMAIL_TO.split(","), msg.as_string())
        print("[Email] ✅ 邮件发送成功！")
        return True
    except smtplib.SMTPAuthenticationError:
        print("[Email] ❌ 认证失败！请检查：")
        print("  1. 是否使用了 Gmail 应用专用密码（不是登录密码）")
        print("  2. 应用专用密码生成：https://myaccount.google.com/apppasswords")
        return False
    except Exception as e:
        print(f"[Email] ❌ 发送失败: {e}")
        return False


def send_test_email() -> bool:
    """发送测试邮件"""
    test_content = """
    <h2 style="color: #059669;">✅ 测试成功！</h2>
    <p>如果你看到这封邮件，说明 AI News Daily Digest 的邮件功能配置正确。</p>
    <p>从明天开始，你将每天收到 AI 新闻日报。</p>
    <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 20px 0;">
    <p style="color: #6b7280; font-size: 13px;">发送时间：""" + _get_today_str() + """</p>
    """
    return send_email(test_content)


if __name__ == "__main__":
    send_test_email()
