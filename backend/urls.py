import os
from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse
from django.conf import settings

def serve_frontend(request):
    try:
        with open(os.path.join(settings.BASE_DIR, 'frontend', 'index.html'), 'r', encoding='utf-8') as f:
            return HttpResponse(f.read(), content_type='text/html')
    except FileNotFoundError:
        return HttpResponse("Frontend not found. Make sure frontend/index.html exists.", status=404)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/tasks/', include('tasks.urls')),
    path('', serve_frontend),
]