"""
INSIGHT AI — Transactional Email Delivery Service
Delivers OTP codes and verification messages with branded HTML templates.
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from core.config import (
    SMTP_HOST,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    EMAIL_FROM,
)
from core.logging_config import logger


def _build_html_email(otp: str, purpose: str) -> str:
    purpose_titles = {
        "signup": "Confirm Your Email Address",
        "login": "Sign In to Your Account",
        "password_reset": "Reset Your Password",
    }
    title = purpose_titles.get(purpose, "Your Verification Code")

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F5F0E6; margin: 0; padding: 24px; color: #17243A; }}
        .container {{ max-width: 480px; margin: 0 auto; background: #ffffff; border-radius: 16px; border: 1px solid #E9DFC9; padding: 36px 32px; box-shadow: 0 4px 12px rgba(23,36,58,0.06); }}
        .logo {{ font-size: 20px; font-weight: 800; color: #17243A; letter-spacing: -0.5px; margin-bottom: 24px; }}
        .logo span {{ color: #F07868; }}
        .title {{ font-size: 22px; font-weight: 700; color: #17243A; margin-bottom: 12px; }}
        .subtitle {{ font-size: 14px; color: #5a6678; line-height: 1.5; margin-bottom: 28px; }}
        .code-box {{ background-color: #F5F0E6; border: 1px dashed #E9DFC9; border-radius: 12px; padding: 20px; text-align: center; margin-bottom: 24px; }}
        .code {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 36px; font-weight: 800; letter-spacing: 8px; color: #17243A; }}
        .footer {{ font-size: 12px; color: #8c97a7; border-top: 1px solid #E9DFC9; padding-top: 20px; margin-top: 24px; line-height: 1.5; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="logo">INSIGHT <span>AI</span></div>
        <div class="title">{title}</div>
        <div class="subtitle">Use the verification code below to complete your authentication. This code expires in <strong>5 minutes</strong>.</div>
        <div class="code-box">
          <div class="code">{otp}</div>
        </div>
        <div class="subtitle" style="font-size: 12px; margin-bottom: 0;">If you did not request this verification code, please disregard this email. Never share this code with anyone.</div>
        <div class="footer">
          INSIGHT AI Analytics Engine &bull; Your data, understood.
        </div>
      </div>
    </body>
    </html>
    """


def send_otp_email(recipient_email: str, otp: str, purpose: str = "login") -> bool:
    """
    Deliver OTP email using SMTP if configured, or development fallback logger.
    """
    subject_map = {
        "signup": "Verify your email for INSIGHT AI",
        "login": "Your INSIGHT AI sign-in code",
        "password_reset": "Reset your INSIGHT AI password",
    }
    subject = subject_map.get(purpose, "Your INSIGHT AI Verification Code")

    # In development or if SMTP is deliberately unconfigured, log safe notice
    if not SMTP_HOST or not SMTP_USERNAME:
        logger.info(
            f"[DEV EMAIL SERVICE] Simulated dispatch to {recipient_email} (purpose: {purpose}). "
            f"SMTP credentials are not configured in environment."
        )
        return True

    # Real SMTP delivery
    try:
        clean_password = SMTP_PASSWORD.replace(" ", "").strip().strip('"').strip("'")
        clean_username = SMTP_USERNAME.strip()

        if not clean_password:
            logger.error(f"Cannot deliver OTP to {recipient_email}: SMTP_PASSWORD is empty or invalid.")
            return False

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = EMAIL_FROM
        msg["To"] = recipient_email

        text_part = MIMEText(
            f"Your INSIGHT AI verification code is: {otp}\nThis code expires in 5 minutes.",
            "plain",
        )
        html_part = MIMEText(_build_html_email(otp, purpose), "html")

        msg.attach(text_part)
        msg.attach(html_part)

        context = ssl.create_default_context()

        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=10, context=context) as server:
                server.ehlo()
                server.login(clean_username, clean_password)
                server.sendmail(EMAIL_FROM, [recipient_email], msg.as_string())
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(clean_username, clean_password)
                server.sendmail(EMAIL_FROM, [recipient_email], msg.as_string())

        logger.info(f"Successfully sent OTP email to {recipient_email}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email via SMTP to {recipient_email}: {type(e).__name__} {e}")
        return False
