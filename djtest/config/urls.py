"""
URL configuration for djtest project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from core.views import io_task, io_task_gather, heavy_io_task, heavy_io_gather

urlpatterns = [
    path("io-task/", io_task),
    path("io-task-gather/", io_task_gather),
    path("heavy-io/", heavy_io_task),
    path("heavy-io-gather/", heavy_io_gather),
]

# uvicorn djtest.asgi:application --reload --port 8010