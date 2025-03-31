from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from .mongo_helper import insert_task, get_tasks, get_task_by_id, update_task, delete_task

def task_list(request):
    tasks = get_tasks()
    return render(request, "tasks_list.html", {"tasks": tasks})

def add_task(request):
    if request.method == "POST":
        task_data = {
            "title": request.POST["title"],
            "description": request.POST["description"],
            "status": "Pending",
        }
        insert_task(task_data)
        return redirect("task_list")
    return render(request, "add_task.html")

def edit_task(request, task_id):
    task = get_task_by_id(task_id)
    if request.method == "POST":
        updates = {
            "title": request.POST["title"],
            "description": request.POST["description"],
            "status": request.POST["status"],
        }
        update_task(task_id, updates)
        return redirect("task_list")
    return render(request, "edit_task.html", {"task": task})

def delete_task_view(request, task_id):
    delete_task(task_id)
    return redirect("task_list")
