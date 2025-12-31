from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import APIView
from .serializers import UserSerializer
from django.contrib.auth.models import User

# Create your views here.

class CreateUserView(APIView):
    def post(self, request):
        user_name = request.data.get('user_name')
        password = request.data.get('password')
        email = request.data.get('email')
        first_name = request.data.get('first_name')
        last_name = request.data.get('last_name')
        create_user = User.objects.create_user(username=user_name, password=password, email=email,
                                                 first_name=first_name, last_name=last_name)
        if create_user:
            create_user.save()
            return Response({"Status":"User registered"}, status=201)
        else:
            return Response({"Status": "Invalid User details"}, status=400)

    def get(self, request):
        get_user = User.objects.all()
        serializer = UserSerializer(get_user, many=True)
        for users in serializer.data:
            users.pop('password')
        return Response(serializer.data, status=200)

    def delete(self, request):
        get_user = User.objects.filter(username=request.data.get('user_name'))
        if get_user:
            get_user.delete()
            return Response({"Status":"User deleted"}, status=200)
        else:
            return Response({"Status":"Invalid User details"}, status=400)