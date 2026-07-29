import os

from celery import Celery
from celery.schedules import crontab

# Встановлює змінну середовища DJANGO_SETTINGS_MODULE, якщо вона ще не встановлена
os.environ.setdefault("DJANGO_SETTINGS_MODULE", 'configs.settings')
# Створює екземпляр Celery
app = Celery('settings')
# Завантажує налаштування Celery із файлу settings.py
app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()
# Створює список періодичних задач для Celery Beat
app.conf.beat_schedule = {
    'send_spam_every_minutes':{
        # Вказує повний шлях до Celery-задачі, яку потрібно виконувати
        'task': 'core.services.email_service.spam',
        # Встановлює розклад запуску задачі
        'schedule': crontab(),
        # 'args':()
    }
}