BASE_DIR = r"C:\Users\hp\Documents\PRL_App-main\app\models"
# app/models/db.gay
import sqlite3
import os
import datetime as dt
DATA_DIR = os.path.join(BASE_DIR, os.pardir, "data")
DATA_DIR = os.path.normpath(DATA_DIR)
DB_FILE = os.path.join(DATA_DIR, "todo.db")
def _ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok = True)
    

def get_conn():
    _ensure_data_dir()
    return sqlite3.connect(DB_FILE)

def init_db():
    _ensure_data_dir()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    context TEXT,
    time TEXT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 3,
    weekday TEXT NOT NULL,
    deleted INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

def add_task(title, context, time, priority, weekday):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO tasks (title, context, time, priority, weekday, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (title, context, time, priority, weekday, dt.datetime.utcnow().isoformat()))
    conn.commit()
    tid = cur.lastrowid
    conn.close()
    return tid

def update_task(task_id, title = None, context = None, time = None, priority = None, weekday = None):
    if not any([title, context, time, priority, weekday]):
        return
    
    conn = get_conn()
    cur = conn.cursor()
    parts = []
    vals = []
    if title != None:
        parts.append("title = ?")
        vals.append(title)
    
    if context != None:
        parts.append("context = ?")
        vals.append(context)
    
    if time != None:
        parts.append("time = ?")
        vals.append(time)
    
    if priority != None:
        parts.append("priority = ?")
        vals.append(priority)
    
    if weekday != None:
        parts.append("weekday = ?")
        vals.append(weekday)
    
    vals.append(task_id)
    cur.execute(f"UPDATE tasks SET {', '.join(parts)} WHERE id = ?", vals)
    conn.commit()
    conn.close()

def soft_delete_task(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET deleted = 1 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def permanently_delete_task(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def restore_task(task_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET deleted = 0 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

def get_tasks_by_weekday(weekday):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT id, title, context, time, priority, weekday, created_at
    FROM tasks
    WHERE weekday = ? AND deleted = 0
    ORDER BY priority ASC, title COLLATE NOCASE ASC
    """, (weekday,))
    rows = cur.fetchall()
    conn.close()
    tasks = []
    for r in rows:
        tasks.append({
        "id": r[0],
        "title": r[1],
        "context": r[2],
        "time": r[3],
        "priority": r[4],
        "weekday": r[5],
        "created_at": r[6]
        })
    
    return tasks

def get_deleted_tasks():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT id, title, context, time, priority, weekday, created_at
    FROM tasks
    WHERE deleted = 1
    ORDER BY created_at DESC
    """)
    rows = cur.fetchall()
    conn.close()
    tasks = []
    for r in rows:
        tasks.append({
        "id": r[0],
        "title": r[1],
        "context": r[2],
        "time": r[3],
        "priority": r[4],
        "weekday": r[5],
        "created_at": r[6]
        })
    
    return tasks

def weekdays():
    return ["SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"]
