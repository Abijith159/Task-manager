# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import check_password
from django.contrib.auth import login
from django.contrib import messages
from .mongo_helper import insert_task, get_tasks, get_task_by_id, update_task, delete_task
from .mongo_client import MongoDBClient
from django.conf import settings
from bson import ObjectId
from django.http import JsonResponse, HttpResponseRedirect
from datetime import datetime, timedelta
from django.shortcuts import get_object_or_404
from django.core.files.storage import FileSystemStorage

db = settings.DATABASE
collection = db["USERS"]

def home(request):
    """Render the home page with a list of tasks."""
    tasks = get_tasks()
    return render(request, "home.html", {"tasks": tasks})

def login_view(request):
    """Handle user login."""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Query MongoDB to validate credentials
        user = db["USERS"].find_one({"user_id": username, "password": password})

        if user:
            # Store user session and redirect to the login page (or another page)
            request.session["user_id"] = str(user["_id"])
            request.session["username"] = user["user_id"]
            messages.success(request, "Login successful!")
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid credentials or unauthorized access.")

    return render(request, "login.html")

def dashboard(request):
    """Render the dashboard with task statistics."""
    user_id = request.session.get("user_id")  # Get the logged-in user's ID from the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})  # Fetch the logged-in user's details

    if not user:
        messages.error(request, "User not found.")
        return redirect("login")

    # Get the user's user_id
    obj_user_id = user["user_id"]

    # Total tasks (assigned to or assigned by the user)
    total_tasks = db["TASK"].count_documents({
        "$or": [
            {"assignedTo": obj_user_id},
            {"assignedBy": obj_user_id},
            {"forwardedTo": obj_user_id}
        ]
    })

    # Completed tasks (assigned to the user)
    completed_tasks = db["TASK"].count_documents({
        "status": "Completed",
        "assignedTo": obj_user_id
    })

    # Ongoing tasks (assigned to or forwarded to the user)
    ongoing_tasks = db["TASK"].count_documents({
        "$and": [
            {"status": "Ongoing"},
            {"$or": [
                {"assignedTo": obj_user_id},
                {"forwardedTo": obj_user_id}
            ]}
        ]
    })

    # Count tasks by priority for ongoing tasks
    priority_counts = {
        "High": db["TASK"].count_documents({
            "$and": [
                {"status": "Ongoing"},
                {"priority": "High"},
                {"$or": [
                    {"assignedTo": obj_user_id},
                    {"forwardedTo": obj_user_id}
                ]}
            ]
        }),
        "Medium": db["TASK"].count_documents({
            "$and": [
                {"status": "Ongoing"},
                {"priority": "Medium"},
                {"$or": [
                    {"assignedTo": obj_user_id},
                    {"forwardedTo": obj_user_id}
                ]}
            ]
        }),
        "Low": db["TASK"].count_documents({
            "$and": [
                {"status": "Ongoing"},
                {"priority": "Low"},
                {"$or": [
                    {"assignedTo": obj_user_id},
                    {"forwardedTo": obj_user_id}
                ]}
            ]
        })
    }

    # Tasks close to their deadline (25% of the time remaining)
    close_to_deadline_tasks = []
    current_date = datetime.now()
    print(current_date)
    tasks = db["TASK"].find({
        "$and": [
            {"status": "Ongoing"},
            {"$or": [
                {"assignedTo": obj_user_id},
                {"forwardedTo": obj_user_id}
            ]}
        ]
    })

    start_year = datetime(current_date.year, 1, 1)
    start_month = datetime(current_date.year, current_date.month, 1)
    start_week =current_date - timedelta(days=current_date.weekday())

    completed_year = db["TASK"].count_documents({
        "dueEnds": {"$gte": start_year, "$lte": current_date}
    })
    completed_month = db["TASK"].count_documents({
        "dueEnds": {"$gte": start_month, "$lte": current_date}
    })
    completed_week = db["TASK"].count_documents({
        "dueEnds": {"$gte": start_week, "$lte": current_date}
    })

    for task in tasks:
        due_begins = task.get("dueBegins")
        due_ends = task.get("dueEnds")
        if due_begins and due_ends:
            due_begins = due_begins if isinstance(due_begins, datetime) else datetime.strptime(str(due_begins), "%Y-%m-%dT%H:%M:%S.%fZ")
            due_ends = due_ends if isinstance(due_ends, datetime) else datetime.strptime(str(due_ends), "%Y-%m-%dT%H:%M:%S.%fZ")
            print(due_ends,due_begins)
            total_duration = due_ends - due_begins
            remaining_duration = due_ends - current_date
            print(remaining_duration.total_seconds() <= ((total_duration.total_seconds())*0.25))
            if remaining_duration.total_seconds() <= ((total_duration.total_seconds())*0.25):  # Check if 25% close to deadline
                close_to_deadline_tasks.append({
                    "title": task["title"],
                    "priority": task["priority"],
                    "status": task["status"],
                    "dueEnds": due_ends,
                })
    print(close_to_deadline_tasks)

    return render(request, "dashboard.html", {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "ongoing_tasks": ongoing_tasks,
        "assigned_tasks": total_tasks - completed_tasks - ongoing_tasks,  # Example calculation
        "priority_counts": priority_counts,
        "close_to_deadline_tasks": close_to_deadline_tasks,  # Pass tasks close to deadline
        "completed_year":completed_year,
        "completed_month":completed_month,
        "completed_week":completed_week,
        "role": user["name"]  # Pass the user's role or name for display
    })

def faculty_members(request):
    """Render the faculty members page."""
    user_id = request.session.get("user_id")  # Get the logged-in user's ID from the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})  # Fetch the logged-in user's details
    if not user:
        messages.error(request, "User not found.")
        return redirect("login")
    hierarchy = ["ceo", "director", "principal", "hod", "faculty"]
    # Get the logged-in user's role
    user_role = user.get("role", "").lower()
    # Find the index of the logged-in user's role in the hierarchy
    try:
        user_role_index = hierarchy.index(user_role)
    except ValueError:
        messages.error(request, "Invalid role.")
        return redirect("login")
    # Get all users with roles lower in the hierarchy
    lower_roles = hierarchy[user_role_index + 1:] 
    query = request.GET.get("q", "").strip()

    if query:
        # Search for team members with the query in their name, email, or role
        team_members = db["USERS"].find({
            "$and": [
                {"$or":
                 [
                     {"role": {"$in": lower_roles}},
                     {"group":user["group"]}
                 ]},
                  # Filter by lower roles
                {
                    "$or": [
                        {"name": {"$regex": query, "$options": "i"}},  # Case-insensitive search in name
                        {"email": {"$regex": query, "$options": "i"}},  # Case-insensitive search in email
                        {"role": {"$regex": query, "$options": "i"}}  # Case-insensitive search in role
                    ]
                }
            ]
        })
    else:
        if user["role"]=="hod":
        # Fetch all team members with roles lower in the hierarchy
            team_members = db["USERS"].find({"$and":
                    [
                        {"role": {"$in": lower_roles}},
                        {"group":user["group"]}
                    ]},)
        else:
            team_members = db["USERS"].find({"role": {"$in": lower_roles}})
    team_members = list(team_members)
    print(team_members)
    return render(request, "Faculty_members.html", {"team_members": team_members, "role": user["name"]})

def view_member_tasks(request, member_id):
    """Display all tasks assigned to a specific team member."""
    try:
        # Fetch the team member's details
        member = db["USERS"].find_one({"name": member_id})
        if not member:
            print("Team member not found.")
            messages.error(request, "Team member not found.")
            return redirect("faculty_members")

        query = request.GET.get("q", "").strip()

        # Fetch all tasks assigned to the team member
        if query:
            # Search for tasks with the query in their title, description, or status
            tasks = db["TASK"].find({
                "$and": [
                    {"assignedTo": member["user_id"]},
                    {
                        "$or": [
                            {"title": {"$regex": query, "$options": "i"}},  # Case-insensitive search in title
                            {"description": {"$regex": query, "$options": "i"}},  # Case-insensitive search in description
                            {"status": {"$regex": query, "$options": "i"}}  # Case-insensitive search in status
                        ]
                    }
                ]
            })
        else:
            # Fetch all tasks assigned to the team member without filtering
            tasks_assigned_to = db["TASK"].find({"assignedTo": member["user_id"]})
            # Fetch all tasks assigned by the team member without filtering
            tasks_assigned_by = db["TASK"].find({"assignedBy": member["user_id"]})

        # Convert MongoDB cursors to lists
        tasks_assigned_to = list(tasks_assigned_to)
        tasks_assigned_by = list(tasks_assigned_by)

        tasks = tasks_assigned_to + tasks_assigned_by

        # Convert ObjectId to string for easier use in the template
        for task in tasks:
            task["_id"] = str(task["_id"])

        return render(request, "member_tasks.html", 
                      {"member": member, 
                        "tasks_assigned_to": tasks_assigned_to,
                        "tasks_assigned_by": tasks_assigned_by,
                        "query": query,
                        "results":tasks})
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        messages.error(request, f"An error occurred: {str(e)}")
        return redirect("faculty_members")


def assigned_tasks(request):
    """Render the Assigned Tasks page."""

    user_id = request.session.get("user_id")  # Assuming user_id is stored in the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})
    role = user["name"] if user else "Unknown Role"
    if user["role"]=="faculty":
        return redirect("ongoing_tasks")
    query = request.GET.get("q", "")  # Get the search query from the request
    if query:
        # Search for tasks with the query in the title, assignedBy, or assignedTo
        assigned_tasks = db["TASK"].find({
            "$and": [
                {"assignedBy": user["user_id"]},
                {
                    "$or": [
                        {"title": {"$regex": query, "$options": "i"}},  # Case-insensitive search in title
                        {"assignedTo": {"$regex": query, "$options": "i"}},  # Case-insensitive search in assignedTo
                        {"status": {"$regex": query, "$options": "i"}}  # Case-insensitive search in status
                    ]
                }
            ]
        })
    else:
        assigned_tasks = list(db["TASK"].find({"assignedBy": user["user_id"]}))
        for task in assigned_tasks:
            task["_id"] = str(task["_id"])

    return render(request, "assigned.html",{"role":role,"assigned_tasks":assigned_tasks})

def ongoing_tasks(request):
    """Render the Ongoing Tasks page."""

    user_id = request.session.get("user_id")  # Assuming user_id is stored in the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})
    role = user["name"] if user else "Unknown Role"

    query = request.GET.get("q", "")  # Get the search query from the request

    if query:
        # Search for tasks with the query in the title
        ongoing_tasks = db["TASK"].find({
            "$and": [
                { "$or":[
                    {"status": "Ongoing"},
                    {"status": "Pending"}
                    ]
                },
                {
                    "$or": [
                        {"assignedTo": user["user_id"]},
                        {"forwardedTo": user["user_id"]}
                    ]
                },
                {
                    "$or": [
                        {"title": {"$regex": query, "$options": "i"}},  # Case-insensitive search in title
                        {"assignedBy": {"$regex": query, "$options": "i"}},  # Case-insensitive search in assignedBy
                        {"assignedTo": {"$regex": query, "$options": "i"}},  # Case-insensitive search in assignedTo
                        {"forwardedTo": {"$regex": query, "$options": "i"}}  # Case-insensitive search in forwardedTo
                    ]
                }
            ]
        })
    else:
        # Fetch all ongoing tasks where the user is either assignedTo or forwardedTo
        ongoing_tasks = db["TASK"].find({
            "$and": [ 
                { "$or":[
                    {"status": "Ongoing"},
                    {"status": "Pending"}
                    ]
                },
                {
                    "$or": [
                        {"assignedTo": user["user_id"]},
                        {"forwardedTo": user["user_id"]}
                    ]
                }
            ]
        })

    ongoing_tasks = list(ongoing_tasks)

    # Pass the user's role and query to the template
    return render(request, "ongoing.html", {
        "role": role,
        "ongoing_tasks": ongoing_tasks,
        "query": query
    })

def update_task(request, task_title):
    """Update a task with a new comment and optionally upload a file."""
    if request.method == "POST":
        # Get the logged-in user's ID
        user_id = request.session.get("user_id")
        user = db["USERS"].find_one({"_id": ObjectId(user_id)})

        if not user:
            messages.error(request, "User not found.")
            return redirect("ongoing_tasks")

        # Get the comment from the form
        comment = request.POST.get("comment")

        # Handle file upload
        uploaded_file = request.FILES.get("file")
        file_url = None
        if uploaded_file:
            fs = FileSystemStorage()
            file_name = fs.save(uploaded_file.name, uploaded_file)
            file_url = fs.url(file_name)

        # Find the task by title
        task = db["TASK"].find_one({"title": task_title})

        if not task:
            messages.error(request, "Task not found.")
            return redirect("ongoing_tasks")

        # Add the comment and file URL to the task's updates
        update_message = f"{user['name']}: {comment}"
        if file_url:
            update_message += f" (Uploaded File:{uploaded_file.name}')"

        db["TASK"].update_one(
            {"title": task_title},
            {"$push": {"updates": update_message}}
        )

        messages.success(request, "Task updated successfully!")
        return redirect("ongoing_tasks")

    return redirect("ongoing_tasks")

def close_task(request, task_title):
    """Close the task by updating its status."""
    if request.method == "POST":
        # Update the task's status to "Completed"
        db["TASK"].update_one(
            {"title": task_title},
            {"$set": {"status": "Completed"}}
        )
        return redirect("ongoing_tasks") 

def completed_tasks(request):
    """Render the Completed Tasks page."""
    query = request.GET.get("q", "")  # Get the search query from the request
    results = []

    user_id = request.session.get("user_id")  # Assuming user_id is stored in the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})
    role = user["name"] if user else "Unknown Role"

    obj_user_id = user["user_id"]
    assigned_tasks = db["TASK"].find({"status": "Completed", "assignedBy": obj_user_id})
    attended_tasks = db["TASK"].find({"status": "Completed", "assignedTo": obj_user_id})

    # Convert MongoDB cursor to a list for easier use in the template
    assigned_tasks = list(assigned_tasks)
    attended_tasks = list(attended_tasks)

    if query:
        # Search in the MongoDB TASK collection
        results = db["TASK"].find({
            "title": {"$regex": query, "$options": "i"}  # Case-insensitive search in the title field
        })
    return render(request, "completed.html", 
                  {"query": query, "results": results,"role":role, "assigned_tasks": assigned_tasks,
        "attended_tasks": attended_tasks,})


def logout_view(request):
    """Log out the user."""
    request.session.flush()  # Clear the session
    messages.success(request, "You have been logged out.")
    return redirect("login")  # Redirect to the login page

def task_list(request):
    tasks = get_tasks()
    return render(request, "tasks_list.html", {"tasks": tasks})

def add_task(request):
    """Add a new task."""
    user_id = request.session.get("user_id")  # Assuming user_id is stored in the session
    user = db["USERS"].find_one({"_id": ObjectId(user_id)})

    if request.method == "POST":
        # Get the form data
        title = request.POST.get("title")
        description = request.POST.get("description")
        priority = request.POST.get("priority")
        assigned_to = request.POST.get("assignedTo")
        forwarded_to = request.POST.get("forwardedTo")
        due_begins = datetime.strptime(request.POST.get("dueBegins"), "%Y-%m-%d")
        due_ends = datetime.strptime(request.POST.get("dueEnds"), "%Y-%m-%d")

        # Validate the assignedTo role
        hierarchy = ["ceo", "director", "principal", "hod", "faculty"]
        user_role = user.get("role", "").lower()
        assigned_to_user = db["USERS"].find_one({"user_id": assigned_to})

        if not assigned_to_user:
            messages.error(request, "The assigned user does not exist.")
            return redirect("assigned_tasks")

        assigned_to_role = assigned_to_user.get("role", "").lower()

        # Check if the assignedTo role is lower in the hierarchy
        if hierarchy.index(assigned_to_role) <= hierarchy.index(user_role):
            messages.error(request, "You can only assign tasks to users with a lower role.")
            return redirect("assigned_tasks")

        # Additional validation for HOD role
        if user_role == "hod":
            user_group = user.get("group", "")
            assigned_to_group = assigned_to_user.get("group", "")

            if user_group != assigned_to_group:
                messages.error(request, "You can only assign tasks to users within your group.")
                return redirect("assigned_tasks")

        # Calculate the status based on the "Opened On" date
        current_date = datetime.now()
        if due_ends < current_date:
            status = "Pending"
        else:
            status = "Ongoing"

        # Create the task data
        task_data = {
            "title": title,
            "description": description,
            "priority": priority,
            "status": status,
            "assignedTo": assigned_to,
            "forwardedTo": forwarded_to,
            "assignedBy": user["user_id"],
            "dueBegins": due_begins,
            "dueEnds": due_ends,
            "updates": []  # Initialize with an empty updates list
        }

        # Insert the task into the database
        db["TASK"].insert_one(task_data)

        # Redirect to the assigned tasks page
        messages.success(request, "Task added successfully!")
        return redirect("assigned_tasks")

    return render(request, "add_task.html")

def edit_task(request, task_title):
    """Edit task details."""
    if request.method == "POST":
        updated_data = {
            "title": request.POST.get("title"),
            "priority": request.POST.get("priority"),
            "status": request.POST.get("status"),
            "assignedTo": request.POST.get("assignedTo"),
            "dueBegins": datetime.strptime(request.POST.get("dueBegins"), "%Y-%m-%d"),
            "dueEnds": datetime.strptime(request.POST.get("dueEnds"), "%Y-%m-%d"),
        }
        db["TASK"].update_one({"title": task_title}, {"$set": updated_data})
        return redirect("assigned_tasks")

def delete_task(request, task_title):
    """Delete a task."""
    db["TASK"].delete_one({"title": task_title})
    return redirect("assigned_tasks")
