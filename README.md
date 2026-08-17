# Task Manager

A Django-based task management web application designed for organizational workflow tracking, task assignment, and employee task monitoring. The project supports role-based task management for users such as CEO, Director, Principal, HOD, and Faculty members.

## Features

- User login and session-based authentication
- Role-based access control
- Dashboard with task overview and key metrics
- Assign tasks to team members and forward tasks when needed
- Track task status: Ongoing, Pending, Completed
- Search and filter tasks by title, status, or assigned user
- View tasks assigned by and assigned to each user
- Deadline monitoring and task urgency tracking
- Upload file updates to tasks
- Faculty/member task management pages

## Tech Stack

- Python
- Django 5.1.7
- MongoDB with PyMongo
- HTML/CSS templates
- dotenv for environment configuration

## Project Structure

```text
Task_manager-final/
├── demo/                  # Virtual environment files
├── task_manager/
│   ├── manage.py
│   ├── requirements.txt
│   ├── .gitignore
│   ├── README.md
│   ├── db.sqlite3
│   ├── media/
│   ├── task/
│   │   ├── templates/
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── mongo_client.py
│   │   ├── mongo_helper.py
│   │   └── ...
│   └── task_manager/
│       ├── settings.py
│       ├── urls.py
│       └── ...
└── ...
```

## Prerequisites

Before running the project, make sure you have:

- Python 3.10 or newer
- pip
- MongoDB running locally or remotely
- Git

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository-url>
cd task_manager
```

### 2. Create a virtual environment

On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root (`task_manager/.env`) and add the following values:

```env
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=task_manager
SECRET_KEY=your_secure_secret_key_here
ALLOWED_HOSTS=127.0.0.1,localhost
```

> Make sure your `.env` file is ignored by Git. The project already includes `.env` in `.gitignore`.

### 5. Start MongoDB

Ensure MongoDB is installed and running. If you are using a local MongoDB instance, the default connection above should work.

### 6. Run database migrations

This project includes Django's default SQLite setup, but the app logic relies on MongoDB for task and user data.

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Then open:

```text
http://127.0.0.1:8000/
```

## User Roles

The application is designed around these roles:

- CEO
- Director
- Principal
- HOD
- Faculty

Roles are used to determine assignment permissions and visibility into task lists.

## Main Pages

- Login page
- Dashboard
- Assigned tasks
- Ongoing tasks
- Completed tasks
- Faculty members
- Member-specific task view

## Notes

- The application stores user and task data in MongoDB collections named `USERS` and `TASK`.
- The `.env` file contains sensitive configuration and should never be pushed to GitHub.
- For production, update the `SECRET_KEY`, enable proper environment handling, and configure an appropriate deployment setup.

## License

This project is for academic or internal project use unless otherwise specified by the owner.
