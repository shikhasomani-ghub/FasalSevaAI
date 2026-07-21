import sqlite3
import tempfile
import os
from config.constants import VERIFIED_COLD_STORAGES

DB_PATH = os.path.join(tempfile.gettempdir(), 'cold_storage.db')

def init_db():
    """Initialize SQLite database with cold storages table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Drop old table if schema is outdated (missing owner_name / available_crates)
    c.execute("PRAGMA table_info(cold_storages)")
    cols = [row[1] for row in c.fetchall()]
    if 'owner_name' not in cols:
        c.execute('DROP TABLE IF EXISTS cold_storages')

    c.execute('''CREATE TABLE IF NOT EXISTS cold_storages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        owner_name TEXT,
        lat REAL NOT NULL,
        lng REAL NOT NULL,
        address TEXT,
        phone TEXT,
        price_per_crate_day REAL DEFAULT 2.0,
        capacity_crates INTEGER DEFAULT 500,
        available_crates INTEGER DEFAULT 500,
        verified INTEGER DEFAULT 0,
        registered_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # Insert pre-verified partner storages
    c.executemany('''INSERT OR IGNORE INTO cold_storages
        (name, owner_name, lat, lng, address, phone,
         price_per_crate_day, capacity_crates, available_crates, verified)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', VERIFIED_COLD_STORAGES)
    conn.commit()
    conn.close()

def get_all_storages():
    """Retrieve all cold storages from database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM cold_storages ORDER BY verified DESC')
    rows = c.fetchall()
    cols = [d[0] for d in c.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]

def get_verified_storages():
    """Retrieve only verified cold storages"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM cold_storages WHERE verified = 1')
    rows = c.fetchall()
    cols = [d[0] for d in c.description]
    conn.close()
    return [dict(zip(cols, row)) for row in rows]

def register_storage(name: str, owner_name: str, lat: float, lng: float,
                    address: str, phone: str, price_per_crate_day: float,
                    capacity_crates: int, available_crates: int):
    """Register a new cold storage"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO cold_storages
        (name, owner_name, lat, lng, address, phone,
         price_per_crate_day, capacity_crates, available_crates, verified)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)''',
        (name, owner_name, lat, lng, address, phone,
         price_per_crate_day, capacity_crates, available_crates))
    conn.commit()
    storage_id = c.lastrowid
    conn.close()
    return storage_id

# Initialize database on import
init_db()
