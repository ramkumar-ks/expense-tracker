from rest_framework import serializers

from .models import Upload

class UploadForm(serializers.ModelSerializer):
    class Meta:
        model = Upload
        fields = ['file', 'uploaded_at']