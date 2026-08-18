"""
ASGI config for configs project.

It exposes the ASGI callable as a module-level variable named ``application``.
"""

import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'configs.settings')

from django.core.asgi import get_asgi_application

from channels.routing import ProtocolTypeRouter, URLRouter
from core.middlewares.socket_middleware import AuthSocketMiddleware

from .routing import websocket_urlpatterns

django_application = get_asgi_application()

application = ProtocolTypeRouter({
    'http': django_application,
    'websocket': AuthSocketMiddleware(
        URLRouter(websocket_urlpatterns)
    ),
})