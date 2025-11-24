import sqlite3
from crypto import encrypt, decrypt

def init_db():
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS passwords(
            service TEXT,
            username TEXT,
            password BLOB
        )
    """)
    conn.commit()
    conn.close()

def store_password(key, service, username, password):
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    enc = encrypt(key, password)
    c.execute("INSERT INTO passwords VALUES(?,?,?)", (service, username, enc))
    conn.commit()
    conn.close()

def get_password(key, service, username):
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("SELECT password FROM passwords WHERE service=? AND username=?", (service, username))
    row = c.fetchone()
    conn.close()

    if row:
        return decrypt(key, row[0])
    return None
