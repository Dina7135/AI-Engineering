import sqlite3
from datetime import datetime, timedelta
import random

# יצירת החיבור למסד הנתונים
conn = sqlite3.connect("data/robots_db.db")
cursor = conn.cursor()

# --- הכנסת נתונים ---

# 1. רובוטים
robots = [
    ('טראמפ', 'רובוט ניקיון', 'מהיר, תקיף, אוהב טקסים', 'סלון', 'active'),
    ('מאסק', 'טכנאי תחזוקה', 'יצירתי, אימפולסיבי, חובב פתרונות', 'חדר עבודה', 'active'),
    ('פוטין', 'מנהל סביבתי', 'רציני, שקט, אוהב שליטה באשפה וצמחים', 'מרפסת', 'active'),
    ('בזוס', 'רובוט כביסה', 'מדויק, אוהב יעילות, שונא קמטים', 'חדר כביסה', 'active'),
    ('גייטס', 'עוזר מטבח', 'שקט, מסודר, אלוף מתכונים', 'מטבח', 'active'),
    ('ביידן', 'עוזר אישי', 'מכבד מסגרות, אחראי על הסדר האישי', 'חדר ילדים', 'active'),
    ('אובמה', 'רובוט היגיינה', 'אלוף בהתמודדות עם לכלוך עיקש – בשקט, בחוכמה ובסטייל נשיאותי', 'אמבטיה', 'active')
]

cursor.executemany("INSERT INTO Robots (name, type, personality_traits, location, status) VALUES (?, ?, ?, ?, ?)", robots)

# 2. משתמשים
users = [
    ('אבא', 'admin'),
    ('אמא', 'admin'),
    ('משה', 'resident'),
    ('שרה', 'resident'),
    ('יעקב', 'resident'),
    ('חיה', 'resident'),
    ('רחל', 'resident'),
    ('דוד', 'resident'),
    ('מרים', 'resident'),
    ('חיים', 'resident')
]
cursor.executemany("INSERT INTO Users (name, role) VALUES (?, ?)", users)

# 3. משימות
# --- הבאת כל הרובוטים מהמסד (id, name, type, location) ---
cursor.execute("SELECT id, name, type, location FROM Robots WHERE status = 'active'")
robots = cursor.fetchall()

# מילון של משימות מותאמות לפי סוג רובוט (type)
tasks_map = {
    'רובוט ניקיון': [
        'שטיפת רצפה',
        'ניקוי אבק',
        'שטיפת חלונות',
        'טאטוא רצפה'
    ],
    'טכנאי תחזוקה': [
        'החלפת נורה',
        'בדיקת מערכת החשמל',
        'תחזוקת רהיטים',
        'תיקון תקלה כללית'
    ],
    'מנהל סביבתי': [
        'השקיית צמחים',
        'פינוי אשפה',
        'בדיקת איכות אוויר',
        'ניטור לחות'
    ],
    'רובוט כביסה': [
        'קיפול כביסה',
        'גיהוץ חולצות',
        'טעינת מכשיר הכביסה'
    ],
    'עוזר מטבח': [
        'הכנת קפה',
        'שטיפת כלים',
        'בישול ארוחת צהריים',
        'אפיית עוגה'
    ],
    'עוזר אישי': [
        'סידור המיטה',
        'איסוף משחקים',
        'צחצוח נעליים',
        'ארגון הארון'
    ],
    'רובוט היגיינה': [
        'ניקוי אמבטיה',
        'חיטוי ידיות',
        'שטיפת רצפה באמבטיה',
        'ניקוי מראות באמבטיה'
    ]
}

statuses = ['pending', 'in_progress', 'completed', 'failed']

tasks = []

for robot_id, name, rtype, location in robots:
    possible_tasks = tasks_map.get(rtype, ['משימה כללית'])
    chosen_tasks = random.sample(possible_tasks, min(3, len(possible_tasks)))

    for task_type in chosen_tasks:
        description = task_type
        status = random.choice(statuses)
        start_time = (datetime(2025, 6, 20) + timedelta(days=random.randint(0, 10), hours=random.randint(6, 20))).isoformat(sep=' ')
        end_time = None if status in ['pending', 'in_progress'] else (datetime.fromisoformat(start_time) + timedelta(minutes=random.randint(10, 45))).isoformat(sep=' ')

        tasks.append((robot_id, random.randint(1, 10), task_type, description, status, start_time, end_time))

cursor.executemany("""
INSERT INTO Tasks (robot_id, user_id, task_type, description, status, start_time, end_time)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", tasks)


# 4. אירועים
event_types = ['battery_low', 'maintenance_needed', 'sensor_error', 'connection_lost', 'task_failed']
events = []
for i in range(10):
    robot_id = random.randint(1, 6)
    event_type = random.choice(event_types)
    description = f'האירוע "{event_type}" התרחש ברובוט'
    timestamp = (datetime(2025, 6, 20) + timedelta(days=random.randint(0, 10), hours=random.randint(0, 23))).isoformat(sep=' ')
    events.append((robot_id, event_type, description, timestamp))

cursor.executemany("""
INSERT INTO Events (robot_id, event_type, description, timestamp)
VALUES (?, ?, ?, ?)
""", events)

# שמירת הנתונים
conn.commit()
conn.close()

print("✓ מסד הנתונים עודכן עם נתוני הדמו לפי הדרישות.")
