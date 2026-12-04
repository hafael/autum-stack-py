import logging
import resend
from app.core.config import settings

resend.api_key = settings.RESEND_API_KEY


class EmailService:
    @staticmethod
    def send_welcome_email(to_email: str, username: str):
        if not settings.RESEND_API_KEY:
            logging.warning("Resend API Key not found. Skipping email.")
            return

        html_content = f"""
        <div style="background-color: #f8fafc; color: #0f172a; padding: 40px; font-family: sans-serif; text-align: center;">
            <div style="max-width: 520px; margin: 0 auto; background: #ffffff; padding: 32px; border-radius: 12px; border: 1px solid #e2e8f0;">
                <h1 style="color: #2563eb; margin-bottom: 16px;">Bem-vindo ao {settings.PROJECT_NAME}!</h1>
                <p style="font-size: 16px;">Olá, <strong>{username}</strong>!</p>
                <p style="color: #475569; line-height: 1.6;">Sua conta foi criada com sucesso. Você já pode acessar a plataforma e começar a utilizar todos os recursos.</p>
                <div style="margin: 32px 0;">
                    <a href="{settings.FRONTEND_URL}" style="background-color: #2563eb; color: #ffffff; padding: 12px 28px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">Acessar Plataforma</a>
                </div>
                <p style="font-size: 12px; color: #94a3b8;">Se você não realizou este cadastro, ignore este e-mail.</p>
            </div>
        </div>
        """

        try:
            resend.Emails.send(
                {
                    "from": settings.EMAIL_FROM,
                    "to": to_email,
                    "subject": f"Bem-vindo ao {settings.PROJECT_NAME}",
                    "html": html_content,
                }
            )
        except Exception as e:
            logging.error(f"Error sending welcome email to {to_email}: {e}")

    @staticmethod
    def send_password_recovery_email(to_email: str, username: str, reset_link: str):
        if not settings.RESEND_API_KEY:
            logging.warning("Resend API Key not found. Skipping email.")
            return

        html_content = f"""
        <div style="background-color: #f8fafc; color: #0f172a; padding: 40px; font-family: sans-serif; text-align: center;">
            <div style="max-width: 520px; margin: 0 auto; background: #ffffff; padding: 32px; border-radius: 12px; border: 1px solid #e2e8f0;">
                <h1 style="color: #2563eb; margin-bottom: 16px;">Recuperação de Senha</h1>
                <p style="font-size: 16px;">Olá, <strong>{username}</strong>!</p>
                <p style="color: #475569; line-height: 1.6;">Recebemos uma solicitação para redefinir a senha da sua conta no {settings.PROJECT_NAME}.</p>
                <div style="margin: 32px 0;">
                    <a href="{reset_link}" style="background-color: #2563eb; color: #ffffff; padding: 12px 28px; text-decoration: none; font-weight: bold; border-radius: 8px; display: inline-block;">Redefinir Minha Senha</a>
                </div>
                <p style="font-size: 12px; color: #94a3b8;">Este link expira em 1 hora. Se você não solicitou a alteração, ignore este e-mail.</p>
            </div>
        </div>
        """

        try:
            resend.Emails.send(
                {
                    "from": settings.EMAIL_FROM,
                    "to": to_email,
                    "subject": f"Recuperação de Senha - {settings.PROJECT_NAME}",
                    "html": html_content,
                }
            )
        except Exception as e:
            logging.error(f"Error sending recovery email to {to_email}: {e}")
