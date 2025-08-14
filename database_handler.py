import sqlite3
import time

DATABASE_NAME = 'harvested_data.db'

def create_tables():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pastes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paste_id TEXT UNIQUE NOT NULL,
            url TEXT NOT NULL,
            timestamp INTEGER NOT NULL,
            size INTEGER,
            title TEXT,
            content TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paste_id TEXT NOT NULL,
            pattern_name TEXT NOT NULL,
            detected_value TEXT NOT NULL,
            timestamp INTEGER NOT NULL,
            FOREIGN KEY (paste_id) REFERENCES pastes(paste_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paste_id TEXT UNIQUE NOT NULL,
            url TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at INTEGER NOT NULL,
            processed_at INTEGER
        )
    ''')

    conn.commit()
    conn.close()

def insert_paste(paste_data):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO pastes (paste_id, url, timestamp, size, title, content)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            paste_data['paste_id'],
            paste_data['url'],
            paste_data['timestamp'],
            paste_data.get('size'),
            paste_data.get('title'),
            paste_data.get('content')
        ))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        # Paste already exists, update it if necessary or just ignore
        pass
    finally:
        conn.close()

def insert_detection(detection_data):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO detections (paste_id, pattern_name, detected_value, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        detection_data['paste_id'],
        detection_data['pattern_name'],
        detection_data['detected_value'],
        detection_data['timestamp']
    ))
    conn.commit()
    conn.close()

def add_task_to_queue(paste_id, url, content):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO tasks_queue (paste_id, url, content, status, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            paste_id,
            url,
            content,
            'pending',
            int(time.time())
        ))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        # Task already exists, ignore
        pass
    finally:
        conn.close()

def get_pending_task():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks_queue WHERE status = 'pending' LIMIT 1")
    task = cursor.fetchone()
    conn.close()
    return task

def update_task_status(task_id, status):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks_queue SET status = ?, processed_at = ? WHERE id = ?",
                   (status, int(time.time()), task_id))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    create_tables()
    print("Database tables created/verified.")


