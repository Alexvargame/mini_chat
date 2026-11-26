from django.shortcuts import render, get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated

from .serializers import RoomSerializer, MessageSerializer
from .models import Room, Message




def chat_page(request):
    return render(request, 'chat/index.html')

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "User already exists"},
                      status=status.HTTP_400_BAD_REQUEST
            )

        new_user = User.objects.create_user(
            username=username,
            password=password
        )

        return Response(
            {"message": "User created successfully", "user_id": new_user.id},
            status=status.HTTP_201_CREATED
        )


class RoomView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        rooms = Room.objects.all()
        serializer = RoomSerializer(rooms, many=True)
        return Response(
            {"message": "Rooms", "data": serializer.data},
            status=status.HTTP_200_OK
        )

    def post(self, request):

        name = request.data.get('name')
        if not name:
            return Response({"error": "Na,me are required"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = RoomSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(
            {"message": "Room created successfully", "data": serializer.data},
            status=status.HTTP_201_CREATED
        )
        return Response({"error": "Error"}, status=status.HTTP_400_BAD_REQUEST)

class MessageView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        room = int(request.GET.get('room'))
        messages = Message.objects.filter(room=room)
        serializer = MessageSerializer(messages, many=True)
        return Response(
            {"message": "Messages", "data": serializer.data},
            status=status.HTTP_200_OK
        )

    def post(self, request):

        room_id = request.data.get('room')
        room = get_object_or_404(Room, id=int(room_id))
        if not room:
            return Response({"error": "Room are required"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = MessageSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(
            {"message": "Message created successfully", "data": serializer.data},
            status=status.HTTP_201_CREATED
        )
        return Response({"error": "Error"}, status=status.HTTP_400_BAD_REQUEST)



class MessageDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, message_id):
        print(f"!!! [DELETE] Пришел запрос на удаление сообщения ID: {message_id} от юзера: {request.user.username}")

        message = get_object_or_404(Message, id=message_id)
        if message.author != request.user:
            print(f"!!! [DELETE] ОШИБКА: {request.user.username} пытается удалить чужое сообщение")
            return Response({"error": "Только автор может удалить сообщение"}, status=403)

        message.delete()
        print(f"!!! [DELETE] УСПЕХ: Сообщение {message_id} удалено из базы")
        return Response({"message": "Удалено"}, status=204)


class CurrentUserAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "username": request.user.username
        })