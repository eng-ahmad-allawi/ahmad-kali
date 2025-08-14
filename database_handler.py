import sqlite3
import time

DATABASE_NAME = 'harvested_data.db'

def create_tables():
    """
    Creates all necessary tables in the database if they don't exist.
    This is the master schema for the entire application.
    """
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    # Table for harvested items (from any source like Pastebin, GitHub, etc.)
    # Renamed from 'pastes' to be more generic.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS harvested_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT UNIQUE NOT NULL,
            source TEXT DEFAULT 'unknown',
            url TEXT NOT NULL,
            timestamp INTEGER NOT NULL,
            size INTEGER,
            title TEXT,
            content TEXT
        )
    ''')

    # Table for pattern detections
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            pattern_name TEXT NOT NULL,
            detected_value TEXT NOT NULL,
            threat_level INTEGER DEFAULT 3,
            timestamp INTEGER NOT NULL,
            FOREIGN KEY (item_id) REFERENCES harvested_items(item_id)
        )
    ''')

    # Table for the task queue
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT UNIQUE NOT NULL,
            url TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at INTEGER NOT NULL,
            processed_at INTEGER
        )
    ''')

    # Table for harvester performance stats
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS harvester_stats (
            source TEXT PRIMARY KEY,
            items_checked INTEGER DEFAULT 0,
            valuable_finds INTEGER DEFAULT 0,
            last_checked TIMESTAMP
        )
    ''')

    # Table for blacklisted proxies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS proxy_blacklist (
            proxy_address TEXT PRIMARY KEY,
            failure_count INTEGER DEFAULT 1,
            first_failed_at TIMESTAMP,
            last_failed_at TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

# --- Functions to interact with the database ---

def insert_harvested_item(item_data):
    """Inserts a new harvested item into the database."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO harvested_items (item_id, source, url, timestamp, size, title, content)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            item_data['item_id'],
            item_data.get('source', 'unknown'),
            item_data['url'],
            item_data['timestamp'],
            item_data.get('size'),
            item_data.get('title'),
            item_data.get('content')
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        pass # Item already exists
    finally:
        conn.close()

def insert_detection(detection_data):
    """Inserts a new detection into the database."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO detections (item_id, pattern_name, detected_value, threat_level, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        detection_data['item_id'],
        detection_data['pattern_name'],
        detection_data['detected_value'],
        detection_data.get('threat_level', 3),
        detection_data['timestamp']
    ))
    conn.commit()
    conn.close()

def add_task_to_queue(item_id, url, content):
    """Adds a new analysis task to the queue."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO tasks_queue (item_id, url, content, status, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (item_id, url, content, 'pending', int(time.time())))
        conn.commit()
    except sqlite3.IntegrityError:
        pass # Task already in queue
    finally:
        conn.close()

def get_pending_task():
    """Retrieves a single pending task from the queue."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks_queue WHERE status = 'pending' LIMIT 1")
    task = cursor.fetchone()
    conn.close()
    return task

def update_task_status(task_id, status):
    """Updates the status of a task in the queue."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks_queue SET status = ?, processed_at = ? WHERE id = ?",
                   (status, int(time.time()), task_id))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    # This part runs only when you execute "python database_handler.py"
    create_tables()
    print("Database tables created/verified successfully.")
