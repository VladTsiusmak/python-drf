from channels.db import database_sync_to_async
from djangochannelsrestframework.decorators import action
from djangochannelsrestframework.generics import GenericAsyncAPIConsumer

from .models import Message


class ChatConsumer(GenericAsyncAPIConsumer):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.room_name = None
        self.user_name = None

    async def connect(self):
        user = self.scope.get('user')

        if not user or user.is_anonymous:
            return await self.close()

        await self.accept()

        self.room_name = self.scope['url_route']['kwargs']['room']
        self.user_name = await self.get_user_name()

        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name,
        )

        await self.channel_layer.group_send(
            self.room_name,
            {
                'type': 'sender',
                'message': f'{self.user_name} connected to chat',
            },
        )

    async def disconnect(self, close_code):
        if self.room_name:
            await self.channel_layer.group_discard(
                self.room_name,
                self.channel_name,
            )

    async def sender(self, data):
        await self.send_json(data)

    @action()
    async def send_message(self, data, request_id, action):
        text = data.get('text') if isinstance(data, dict) else str(data)

        if not text:
            return

        message = await self.create_message(text)

        await self.channel_layer.group_send(
            self.room_name,
            {
                'type': 'sender',
                'message': message['text'],
                'user': message['user'],
                'room': message['room'],
                'created_at': message['created_at'],
                'id': request_id,
            },
        )

    @action()
    async def update_message(self, data, request_id, action):
        await self.channel_layer.group_send(
            self.room_name,
            {
                'type': 'sender',
                'action': 'update_message',
                'id': request_id,
                'message': data,
                'user': self.user_name,
            }
        )

    @action()
    async def delete_message(self, data, request_id, action):
        await self.channel_layer.group_send(
            self.room_name,
            {
                'type':'sender',
                'action': 'delete_message',
                'id': data,
                'request_id': request_id,
                'user': self.user_name,
            }
        )


    @database_sync_to_async
    def get_user_name(self):
        return str(self.scope['user'])

    @database_sync_to_async
    def create_message(self, text):
        message = Message.objects.create(
            user=self.scope['user'],
            room=self.room_name,
            text=text,
        )

        return {
            'text': message.text,
            'user': str(message.user),
            'room': message.room,
            'created_at': message.created_at.isoformat(),
        }