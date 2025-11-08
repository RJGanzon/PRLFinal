import os
import sys
from gaylingo_interpreter import run_gaylingo
# Path to this controller folder
# Path to db.gay
db_path = os.path.join(current_dir,"..","models")
db_path = os.path.normpath(db_path)
# Run the interpreter to generate db.py
run_gaylingo(os.path.join(db_path, "db.gay"))
if db_path not in sys.path:
    sys.path.append(db_path)
    print(sys.path)

# Import the generated db.py
import db
def init():
    db.init_db()

def list_tasks_for_weekday(weekday):
    return db.get_tasks_by_weekday(weekday)

def create_task(title, context, time, priority, weekday):
    return db.add_task(title=title, context=context, time=time, priority=priority, weekday=weekday)

def edit_task(task_id, title=None, context=None, time=None, priority=None, weekday=None):
    return db.update_task(task_id, title=title, context=context, time=time, priority=priority, weekday=weekday)

def delete_task(task_id):
    return db.soft_delete_task(task_id)

def permanently_delete_task(task_id):
    return db.permanently_delete_task(task_id)

def restore_task(task_id):
    return db.restore_task(task_id)

def list_deleted_tasks():
    return db.get_deleted_tasks()

def weekdays():
    return db.weekdays()
