from django.urls import path
from .views import login_view, home, add_task, edit_task, delete_task,assigned_tasks

urlpatterns = [
    path("", login_view, name="login"),
  # Redirect to home after login
    path("add/", add_task, name="add_task"),
    path('assigned_tasks/', assigned_tasks, name='assigned_tasks'),
    path("edit_task/<str:task_title>/", edit_task, name="edit_task"),
    path("delete_task/<str:task_title>/", delete_task, name="delete_task"),
]
