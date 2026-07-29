# Імпортує створений Celery application
from .celery import app as celery_app

# Робить його доступним при імпорті пакета
__all__ = ['celery_app']
