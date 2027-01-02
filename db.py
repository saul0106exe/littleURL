import sqlite3

def connect(path="urls.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row

    return conn

def init_db():
    conn =  connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            long_url TEXT NOT NULL,
            clicks INTEGER NOT NULL DEFAULT 0,
            expires_at INTEGER
        )
    """
    )
    conn.commit()
    conn.close()