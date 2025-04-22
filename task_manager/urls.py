"""
URL configuration for task_manager project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.contrib import admin
from django.urls import path, include
from task.views import login_view, faculty_members,assigned_tasks, ongoing_tasks, completed_tasks,logout_view,update_task,close_task,delete_task ,edit_task,add_task,view_member_tasks,dashboard
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('dashboard/',dashboard, name='dashboard'),

    path('faculty_members/',faculty_members,name='faculty_members'), # URL for faculty members page
    path('view_member_tasks/<str:member_id>/',view_member_tasks, name='view_member_tasks'),

    path('', login_view, name='login'), # Set the login page as the default view

    path('assigned/', assigned_tasks, name='assigned_tasks'),  # Assigned Tasks page
    path('delete_task/<str:task_title>/', delete_task, name='delete_task'),
    path('edit_task/<str:task_title>/', edit_task, name='edit_task'),
    path('add_task/', add_task, name='add_task'),

    path('ongoing/', ongoing_tasks, name='ongoing_tasks'),  # Ongoing Tasks page
    path('update_task/<str:task_title>/', update_task, name='update_task'),
    path('close_task/<str:task_title>/', close_task, name='close_task'),

    path('completed/', completed_tasks, name='completed_tasks'),  # Completed Tasks page
    path('tasks/', include('task.urls')),  # Include other task-related URLs
    path('logout/', logout_view, name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
