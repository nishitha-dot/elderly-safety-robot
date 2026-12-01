import sqlite3
import time
from config import DB_FILE

_conn = sqlite3.connect(DB_FILE, check_same_thread=False)
_conn.execute("CREATE TABLE IF NOT EXISTS events (ts REAL, kind TEXT, value TEXT)")
_conn.commit()

def log(kind, value=""):
    _conn.execute("INSERT INTO events VALUES (?,?,?)", (time.time(), kind, str(value)))
    _conn.commit()
