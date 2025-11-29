from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.analyze_tasks, name='analyze'),
    path('suggest/', views.suggest_today, name='suggest'),
]