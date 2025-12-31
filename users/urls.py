# from django.contrib import admin
from django.urls import path
from .views import CreateUserView
create_user = CreateUserView.as_view()

urlpatterns = [
    path('register/', create_user, name='create_user'),
]
