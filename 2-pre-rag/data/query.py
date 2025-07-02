import sqlite3
import json

def fetch_all_data(db_path='data/robots_db.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    result = {}

    # 1. משימות עם שם רובוט, חדר ושם משתמש
    cursor.execute("""
        SELECT
            Tasks.id,
            Tasks.robot_id,
            Tasks.user_id,
            Tasks.task_type,
            Tasks.description,
            Tasks.status,
            Tasks.start_time,
            Tasks.end_time,
            Robots.name AS robot_name,
            Robots.location AS robot_location,
            Users.name AS user_name
        FROM Tasks
        JOIN Robots ON Tasks.robot_id = Robots.id
        JOIN Users ON Tasks.user_id = Users.id
    """)
    tasks = cursor.fetchall()
    # שמירת רשימה של dict לכל שורה
    result['tasks'] = [dict(zip([column[0] for column in cursor.description], row)) for row in tasks]

    # 2. כל הרובוטים
    cursor.execute("SELECT * FROM Robots")
    robots = cursor.fetchall()
    result['robots'] = [dict(zip([column[0] for column in cursor.description], row)) for row in robots]

    # 3. כל האירועים
    cursor.execute("SELECT * FROM Events")
    events = cursor.fetchall()
    result['events'] = [dict(zip([column[0] for column in cursor.description], row)) for row in events]

    # 4. כל המשתמשים
    cursor.execute("SELECT * FROM Users")
    users = cursor.fetchall()
    result['users'] = [dict(zip([column[0] for column in cursor.description], row)) for row in users]

    conn.close()
    
    # המרה ל-JSON
    json_string = json.dumps(result, ensure_ascii=False, indent=2)

    return json_string
