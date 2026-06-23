from django.urls import path
from .views import chat,signup_view,login_view

urlpatterns = [
    path('chat/', chat),
    path("signup/", signup_view),
    path('login/', login_view),
]