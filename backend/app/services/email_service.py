import logging
import resend
from app.core.config import settings
from app.core.i18n import DEFAULT_LOCALE, t

resend.api_key = settings.RESEND_API_KEY


class EmailService:
    @staticmethod
    def send_welcome_email(
        to_email: str, username: str, language: str = DEFAULT_LOCALE
    ):
        if not settings.RESEND_API_KEY:
            logging.warning("Resend API Key not found. Skipping email.")
            return

        title = t("emails.welcome_title", locale=language, project_name=settings.PROJECT_NAME)
        greeting = t("emails.welcome_greeting", locale=language, username=username)
        body = t("emails.welcome_body", locale=language)
        cta = t("emails.welcome_cta", locale=language)
        footer = t("emails.welcome_footer", locale=language)
        subject = t("emails.welcome_subject", locale=language, project_name=settings.PROJECT_NAME)

        html_content = f"""
        <div style="background-color: #f8fafc; color: #0f172a; padding: 40px; font-family: sans-serif; text-align: center;">
            <div style="max-width: 520px; margin: 0 auto; background: #ffffff; padding: 32px; border-radius: 12px; border: 1px solid #e2e8f0;">
                <h1 style="color: #2563eb; margin-bottom: 16px;">{title}</h1>
                <p style="font-size: 16px;">{greeting}</p>
                <p style="color: #475569; line-height: 1.6;">{body}</p>
                <div style="margin: 32px 0;">
                    <a href="{settings.FRONTEND_URL}" style="background-color: #2563eb; color: #ffffff; padding: 12px 28px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">{cta}</a>
                </div>
                <p style="font-size: 12px; color: #94a3b8;">{footer}</p>
            </div>
        </div>
        """

        try:
            resend.Emails.send(
                {
                    "from": settings.EMAIL_FROM,
                    "to": to_email,
                    "subject": subject,
                    "html": html_content,
                }
            )
        except Exception as e:
            logging.error(f"Error sending welcome email to {to_email}: {e}")

    @staticmethod
    def send_password_recovery_email(
        to_email: str, username: str, reset_link: str, language: str = DEFAULT_LOCALE
    ):
        if not settings.RESEND_API_KEY:
            logging.warning("Resend API Key not found. Skipping email.")
            return

        title = t("emails.recovery_title", locale=language)
        greeting = t("emails.recovery_greeting", locale=language, username=username)
        body = t("emails.recovery_body", locale=language, project_name=settings.PROJECT_NAME)
        cta = t("emails.recovery_cta", locale=language)
        footer = t("emails.recovery_footer", locale=language)
        subject = t("emails.recovery_subject", locale=language, project_name=settings.PROJECT_NAME)

        html_content = f"""
        <div style="background-color: #f8fafc; color: #0f172a; padding: 40px; font-family: sans-serif; text-align: center;">
            <div style="max-width: 520px; margin: 0 auto; background: #ffffff; padding: 32px; border-radius: 12px; border: 1px solid #e2e8f0;">
                <h1 style="color: #2563eb; margin-bottom: 16px;">{title}</h1>
                <p style="font-size: 16px;">{greeting}</p>
                <p style="color: #475569; line-height: 1.6;">{body}</p>
                <div style="margin: 32px 0;">
                    <a href="{reset_link}" style="background-color: #2563eb; color: #ffffff; padding: 12px 28px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">{cta}</a>
                </div>
                <p style="font-size: 12px; color: #94a3b8;">{footer}</p>
            </div>
        </div>
        """

        try:
            resend.Emails.send(
                {
                    "from": settings.EMAIL_FROM,
                    "to": to_email,
                    "subject": subject,
                    "html": html_content,
                }
            )
        except Exception as e:
            logging.error(f"Error sending recovery email to {to_email}: {e}")

    @staticmethod
    def send_verification_email(
        to_email: str, username: str, verify_link: str, language: str = DEFAULT_LOCALE
    ):
        if not settings.RESEND_API_KEY:
            logging.warning("Resend API Key not found. Skipping email.")
            return

        title = t("emails.verify_title", locale=language)
        greeting = t("emails.verify_greeting", locale=language, username=username)
        body = t("emails.verify_body", locale=language, project_name=settings.PROJECT_NAME)
        cta = t("emails.verify_cta", locale=language)
        footer = t("emails.verify_footer", locale=language)
        subject = t("emails.verify_subject", locale=language, project_name=settings.PROJECT_NAME)

        html_content = f"""
        <div style="background-color: #f8fafc; color: #0f172a; padding: 40px; font-family: sans-serif; text-align: center;">
            <div style="max-width: 520px; margin: 0 auto; background: #ffffff; padding: 32px; border-radius: 12px; border: 1px solid #e2e8f0;">
                <h1 style="color: #2563eb; margin-bottom: 16px;">{title}</h1>
                <p style="font-size: 16px;">{greeting}</p>
                <p style="color: #475569; line-height: 1.6;">{body}</p>
                <div style="margin: 32px 0;">
                    <a href="{verify_link}" style="background-color: #2563eb; color: #ffffff; padding: 12px 28px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">{cta}</a>
                </div>
                <p style="font-size: 12px; color: #94a3b8;">{footer}</p>
            </div>
        </div>
        """

        try:
            resend.Emails.send(
                {
                    "from": settings.EMAIL_FROM,
                    "to": to_email,
                    "subject": subject,
                    "html": html_content,
                }
            )
        except Exception as e:
            logging.error(f"Error sending verification email to {to_email}: {e}")
