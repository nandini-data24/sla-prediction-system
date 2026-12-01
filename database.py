import sqlite3
import pandas as pd
from datetime import datetime

def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    # We added ticket_id, deadline, and penalty_cost
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ticket_id TEXT,
            priority INTEGER,
            risk REAL,
            prediction TEXT,
            deadline TEXT,
            penalty_cost INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def save_prediction(ticket_id, priority, risk, prediction, deadline, penalty_cost):
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO predictions (timestamp, ticket_id, priority, risk, prediction, deadline, penalty_cost)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now(), ticket_id, priority, risk, prediction, deadline, penalty_cost))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect('history.db')
    df = pd.read_sql_query('SELECT * FROM predictions ORDER BY id DESC LIMIT 50', conn)
    conn.close()
    return df

def get_daily_summary():
    conn = sqlite3.connect('history.db')
    today = datetime.now().strftime('%Y-%m-%d')
    df = pd.read_sql_query(f"SELECT prediction, penalty_cost FROM predictions WHERE timestamp LIKE '{today}%'", conn)
    conn.close()
    
    total = len(df)
    high_risk = len(df[df['prediction'] == 'HIGH'])
    low_risk = len(df[df['prediction'] == 'LOW'])
    total_penalty = df['penalty_cost'].sum()
    
    return total, high_risk, low_risk, total_penalty