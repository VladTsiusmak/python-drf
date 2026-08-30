import datetime

from django.db.models.expressions import F

from channels.db import database_sync_to_async
from djangochannelsrestframework.decorators import action
from djangochannelsrestframework.generics import GenericAsyncAPIConsumer

from apps.chat.models import ChatRoomModels, MessageModel


class ChatConsumer(GenericAsyncAPIConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.room = None
        self.user_name = None

    async def connect(self):
        if not self.scope['user']:
            return await self.close()

        await self.accept()
        room_name = self.scope['url_route']['kwargs']['room']
        self.room, _ = await ChatRoomModels.objects.aget_or_create(name=room_name)
        self.user_name = await self.get_profile_name()
        await self.channel_layer.group_add(
            self.room.name,
            self.channel_name
        )

        messages = await self.get_last_five_messages()

        for msg_id, name, text in messages:
            await self.sender({
                    'id': msg_id,
                    'message': text,
                    'user': name,
            })

        await self.channel_layer.group_send(
            self.room.name,
            {
                'type': 'sender',
                'message': f'{self.user_name} connected to chat'
            }
        )

    async def sender(self, data):
        print(data)
        await self.send_json(data)

    @action()
    async def send_message(self, data, request_id, action, **kwargs):
        message = await MessageModel.objects.acreate(
            room=self.room, user=self.scope['user'], text=data
        )
        await self.channel_layer.group_send(
            self.room.name,
            {
                'type': 'sender',
                'message': data,
                'user': self.user_name,
                'id': message.id
            }
        )

    @action()
    async def update_message(self, data, request_id, action, **kwargs):
        # request_id тут - це id повідомлення, яке редагуємо (так надсилає фронтенд)
        message = await self.get_message(request_id)

        if message is None or message.user_id != self.scope['user'].id:
            return

        message.text = data
        await self.save_message(message)

        await self.channel_layer.group_send(
            self.room.name,
            {
                'type': 'sender',
                'action': 'update_message',
                'id': message.id,
                'message': data,
            }
        )

    @action()
    async def delete_message(self, data, request_id, action, **kwargs):
        # data тут - це id повідомлення, яке видаляємо (так надсилає фронтенд)
        message = await self.get_message(data)

        if message is None or message.user_id != self.scope['user'].id:
            return

        await self.delete_message_obj(message)

        await self.channel_layer.group_send(
            self.room.name,
            {
                'type': 'sender',
                'action': 'delete_message',
                'id': data,
            }
        )

    @database_sync_to_async
    def get_profile_name(self):
        user = self.scope['user']
        return user.profile.name

    @database_sync_to_async
    def get_last_five_messages(self):
        res = self.room.messages.annotate(
            name=F('user__profile__name')
        ).values('id', 'text', 'name').order_by('-id')[:5]

        return reversed([(message['id'], message['name'], message['text']) for message in res])

    @database_sync_to_async
    def get_message(self, message_id):
        return MessageModel.objects.filter(id=message_id, room=self.room).first()

    @database_sync_to_async
    def save_message(self, message):
        message.save()

    @database_sync_to_async
    def delete_message_obj(self, message):
        message.delete()