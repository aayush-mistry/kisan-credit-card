import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'farmers.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_type TEXT,
            rainfall INTEGER,
            land_size REAL,
            loan_amount INTEGER,
            market_trend INTEGER,
            risk_category TEXT,
            key_factors TEXT,
            status TEXT DEFAULT 'Pending',
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_prediction(crop_type, rainfall, land_size, loan_amount, market_trend, risk_category, key_factors):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (crop_type, rainfall, land_size, loan_amount, market_trend, risk_category, key_factors, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')
    ''', (crop_type, rainfall, land_size, loan_amount, market_trend, risk_category, key_factors))
    conn.commit()
    prediction_id = cursor.lastrowid
    conn.close()
    return prediction_id

def fetch_all_records():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM predictions ORDER BY timestamp DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_status(record_id, status):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE predictions SET status = ? WHERE id = ?', (status, record_id))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    return rows_affected > 0

def fetch_metrics():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM predictions')
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM predictions WHERE status = 'Approved'")
    approved = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM predictions WHERE risk_category = 'High'")
    high_risk = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM predictions WHERE status = 'Pending'")
    pending = cursor.fetchone()[0]
    
    conn.close()
    return {
        'total_applications': total,
        'approved_applications': approved,
        'high_risk_applications': high_risk,
        'pending_reviews': pending
    }

if __name__ == '__main__':
    init_db()
    print("Database initialized.")
