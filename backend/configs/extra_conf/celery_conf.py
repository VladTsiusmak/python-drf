# Вказує адресу брокера повідомлень, через який Django та Celery обмінюються задачами
CELERY_BROKER_URL = 'redis://redis:6379/0'
# Вказує, де Celery буде зберігати результати виконання задач
CELERY_RESULTS_BACKEND = 'django-db'
# Визначає, які формати повідомлень Celery може приймати
CELERY_ACCEPT_CONTENT = ['application/json']
# Вказує, що перед відправкою задачі всі її параметри будуть перетворені у формат JSON
CELERY_TASK_SERIALIZER = 'json'
# Після виконання задачі її результат також перетворюється у JSON перед збереженням
CELERY_RESULT_SERIALIZER = 'json'
# Вказує Celery Beat використовувати Database Scheduler замість статичного розкладу з коду
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'