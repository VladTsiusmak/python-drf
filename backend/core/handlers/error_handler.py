from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


# Створюється власний глобальний обробник помилок
def error_handler(exc: Exception, context: dict):
    # Створюється словник, який пов'язує назву винятку з функцією, що його обробляє
    handlers = {
        "JWTException": _jwt_validation_exception_handler
    }
    # Викликається стандартний обробник Django REST Framework
    response = exception_handler(exc, context)
    # Отримує назву класу винятку у вигляді рядка
    exc_class = exc.__class__.__name__

    # Перевіряє, чи є окремий обробник для цього типу помилки
    if exc_class in handlers:
        # Викликає відповідну функцію-обробник зі словника
        return handlers[exc_class](exc, context)

    return response

# Окрема функція для обробки помилок JWT
def _jwt_validation_exception_handler(exc, context):
    return Response({"detail": "JWT expired or invalid"}, status.HTTP_401_UNAUTHORIZED)