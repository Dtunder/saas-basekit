import sqlite3
from typing import Optional, Dict, Any
from src.config import DATABASE_PATH

def get_connection(db_path: str = DATABASE_PATH) -> sqlite3.Connection:
    # Enable URI mode if db_path starts with file: to support shared memory DBs in tests
    is_uri = db_path.startswith('file:')
    conn = sqlite3.connect(db_path, check_same_thread=False, uri=is_uri)
    conn.row_factory = sqlite3.Row
    return conn

# Global to maintain shared memory connections in tests
_MEM_DB_CONNS = {}

def init_db(db_path: str = DATABASE_PATH):
    global _MEM_DB_CONNS
    conn = get_connection(db_path)
    if db_path.startswith('file:'):
        _MEM_DB_CONNS[db_path] = conn

    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            subscription_tier TEXT DEFAULT 'free'
        )
    ''')
    conn.commit()

    # Close normally if not an in-memory DB we need to keep alive
    if not db_path.startswith('file:'):
        conn.close()

def create_user(email: str, password_hash: str, db_path: str = DATABASE_PATH) -> Optional[int]:
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO users (email, password_hash) VALUES (?, ?)',
            (email, password_hash)
        )
        user_id = cursor.lastrowid
        conn.commit()
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_email(email: str, db_path: str = DATABASE_PATH) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def update_subscription(email: str, tier: str, db_path: str = DATABASE_PATH) -> bool:
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE users SET subscription_tier = ? WHERE email = ?',
        (tier, email)
    )
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0

# Initialize default DB
init_db()
