import sqlite3
import hashlib

# Standardized Database Name
DB_NAME = "catchthephish.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Create users table
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (username TEXT PRIMARY KEY, password TEXT)''')
    # Standardized table name to 'history' to match your fetch functions
    cursor.execute('''CREATE TABLE IF NOT EXISTS history 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       username TEXT, 
                       url TEXT, 
                       status TEXT, 
                       timestamp TEXT)''')
    conn.commit()
    conn.close()

def add_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        hashed_pw = hashlib.sha256(password.encode()).hexdigest()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_pw))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def check_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username = ?", (username,))
    data = c.fetchone()
    conn.close()

    if data is None:
        return "not_found"

    hashed_input = hashlib.sha256(password.encode()).hexdigest()
    if data[0] == hashed_input:
        return "success"
    else:
        return "wrong_password"

def add_scan_to_db(username, url, status, timestamp):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Ensure table name 'history' matches init_db
    c.execute("INSERT INTO history (username, url, status, timestamp) VALUES (?, ?, ?, ?)",
              (username, url, status, timestamp))
    conn.commit()
    conn.close()

def get_user_history(username):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Retrieve data from 'history' table
    c.execute("SELECT url, status, timestamp FROM history WHERE username = ? ORDER BY id DESC", (username,))
    rows = c.fetchall()
    conn.close()
    return [{"URL": r[0], "Status": r[1], "Time": r[2]} for r in rows]
