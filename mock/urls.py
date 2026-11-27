"""URL configuration for mock app."""
from django.urls import path
from . import views

urlpatterns = [
    path('token/', views.token_obtain, name='token_obtain'),
    path('token/refresh/', views.token_refresh, name='token_refresh'),
    path('ip/', views.get_ip, name='get_ip'),
    path('ci-code/', views.get_ci_code, name='get_ci_code'),
    path('ecs/', views.create_ecs, name='create_ecs'),
    path('ecs/callback/', views.ecs_callback, name='ecs_callback'),
]