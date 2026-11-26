from rest_framework import serializers
from .models import Room, Message


class RoomSerializer(serializers.ModelSerializer):

    class Meta:
        model = Room
        fields = ['id', 'name', 'created_by']
        read_only_fields = ['created_by']


class MessageSerializer(serializers.ModelSerializer):
    author_username = serializers.ReadOnlyField(source='author.username')

    class Meta:
        model = Message
        fields = ['author', 'text', 'room',
                  'created_at', 'updated_at', 'author_username']
        read_only_fields = ['created_at', 'updated_at', 'author']

