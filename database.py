import sqlite3
import pandas as pd
from datetime import datetime

def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            priority INTEGER,
            reassignments INTEGER,
            risk REAL,
            prediction TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_prediction(priority, reassignments, risk, prediction):
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO predictions (timestamp, priority, reassignments, risk, prediction)
        VALUES (?, ?, ?, ?, ?)
    ''', (datetime.now(), priority, reassignments, risk, prediction))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect('history.db')
    df = pd.read_sql_query('SELECT * FROM predictions ORDER BY id DESC LIMIT 50', conn)
    conn.close()
    return df