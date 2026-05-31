import sqlite3
import os
from datetime import datetime

DB_PATH = 'history.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the SQLite database schema if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            news_text TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            model_used TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def save_prediction(news_text, prediction, confidence, model_used):
    """Saves a prediction entry into the history table."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO prediction_history (news_text, prediction, confidence, model_used)
        VALUES (?, ?, ?, ?)
    ''', (news_text, prediction, confidence, model_used))
    conn.commit()
    conn.close()

def get_history(limit=100):
    """Retrieves prediction history sorted by most recent."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, datetime(timestamp, 'localtime') as formatted_time, news_text, prediction, confidence, model_used
        FROM prediction_history
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    
    # Convert list of rows to standard list of dicts for JSON serialization
    history = []
    for row in rows:
        history.append({
            'id': row['id'],
            'timestamp': row['formatted_time'],
            'news_text': row['news_text'],
            'prediction': row['prediction'],
            'confidence': row['confidence'],
            'model_used': row['model_used']
        })
        
    conn.close()
    return history

def clear_history():
    """Deletes all records from the prediction history table."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM prediction_history')
    conn.commit()
    conn.close()
