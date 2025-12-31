from django.shortcuts import render
from rest_framework.response import Response
from rest_framework import status
from .models import Upload
from.serializers import UploadForm
from rest_framework.views import APIView
# Create your views here.

class UploadView(APIView):
    def post(self, request):
        request_data = request.data
        form = UploadForm(data=request_data)
        if form.is_valid():
            form.save()
            return Response(form.data, status=status.HTTP_201_CREATED)
        return Response(form.errors, status=status.HTTP_400_BAD_REQUEST)

