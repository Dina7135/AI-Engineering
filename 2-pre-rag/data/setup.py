import sqlite3

# התחברות לקובץ בסיס הנתונים (ייבנה אם לא קיים)
conn = sqlite3.connect("data/robots_db.db")
cursor = conn.cursor()


# טבלת רובוטים
cursor.execute("""
CREATE TABLE IF NOT EXISTS Robots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL,
    personality_traits TEXT,
    location TEXT,
    status TEXT DEFAULT 'active'
)
""")

# טבלת משתמשים
cursor.execute("""
CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    role TEXT DEFAULT 'resident'
)
""")

# טבלת משימות (עם user_id)
cursor.execute("""
CREATE TABLE IF NOT EXISTS Tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    robot_id INTEGER,
    user_id INTEGER,
    task_type TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'pending',
    start_time TEXT,
    end_time TEXT,
    FOREIGN KEY (robot_id) REFERENCES Robots(id),
    FOREIGN KEY (user_id) REFERENCES Users(id)
)
""")

# טבלת אירועים
cursor.execute("""
CREATE TABLE IF NOT EXISTS Events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    robot_id INTEGER,
    event_type TEXT NOT NULL,
    description TEXT,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (robot_id) REFERENCES Robots(id)
)
""")

# שמירת שינויים וסגירה
conn.commit()
conn.close()

print("✓ טבלאות בסיס הנתונים נוצרו בהצלחה.")
