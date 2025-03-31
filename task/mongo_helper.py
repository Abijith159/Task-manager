from django.conf import settings

# Access the MongoDB client and database from settings
client = settings.client
db = settings.db  # Access MongoDB instance

def insert_task(task_data):
    """Insert a new task into the MongoDB collection."""
    return db.tasks.insert_one(task_data)

def get_tasks():
    """Retrieve all tasks."""
    return list(db.tasks.find())

def get_task_by_id(task_id):
    """Retrieve a specific task by ID."""
    from bson.objectid import ObjectId
    return db.tasks.find_one({"_id": ObjectId(task_id)})

def update_task(task_id, updates):
    """Update a task."""
    from bson.objectid import ObjectId
    return db.tasks.update_one({"_id": ObjectId(task_id)}, {"$set": updates})

def delete_task(task_id):
    """Delete a task."""
    from bson.objectid import ObjectId
    return db.tasks.delete_one({"_id": ObjectId(task_id)})
