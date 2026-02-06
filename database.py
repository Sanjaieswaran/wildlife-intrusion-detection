import sqlite3

def init_db():
    """Initializes the database and creates the detections table if it doesn't exist."""
    conn = sqlite3.connect('wildlife.db')
    cursor = conn.cursor()
    
    # Create table to store detection logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            species TEXT NOT NULL,
            confidence REAL NOT NULL,
            image_path TEXT
        )
    ''')
    
    print("Database initialized and 'detections' table created.")
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
