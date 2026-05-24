import logging
import smtplib
from flask import current_app

from utils.time import utcnow

log = logging.getLogger(__name__)


class NotificationService:
    def __init__(self):
        self.notifications = []

    def _smtp_config(self):
        cfg = current_app.config
        return cfg['SMTP_HOST'], cfg['SMTP_PORT'], cfg['SMTP_USER'], cfg['SMTP_PASSWORD']

    def send_email(self, to, subject, body):
        host, port, user, password = self._smtp_config()
        if not host or not user:
            log.warning('smtp.not_configured, skipping email to=%s', to)
            return False
        try:
            server = smtplib.SMTP(host, port)
            server.starttls()
            server.login(user, password)
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(user, to, message)
            server.quit()
            log.info('email.sent to=%s', to)
            return True
        except Exception:
            log.exception('email.send_failed to=%s', to)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (
            f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
            f"Prioridade: {task.priority}\nStatus: {task.status}"
        )
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': utcnow(),
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [n for n in self.notifications if n['user_id'] == user_id]
