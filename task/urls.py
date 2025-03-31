from django.urls import path
from .views import task_list, add_task, edit_task, delete_task_view

urlpatterns = [
    path("", task_list, name="task_list"),
    path("add/", add_task, name="add_task"),
    path("edit/<str:task_id>/", edit_task, name="edit_task"),
    path("delete/<str:task_id>/", delete_task_view, name="delete_task"),
]
