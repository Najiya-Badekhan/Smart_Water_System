import sqlite3

def create_database():
    conn = sqlite3.connect("water_system.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS water_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            address TEXT NOT NULL,
            quantity TEXT NOT NULL,
            required_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            tanker_number TEXT,
            scheduled_date TEXT,
            scheduled_time TEXT,
            request_type TEXT DEFAULT 'Normal'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS water_resources (
            id INTEGER PRIMARY KEY,
            available_water INTEGER DEFAULT 10000,
            tanker_capacity INTEGER DEFAULT 5000
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO water_resources
        (id, available_water, tanker_capacity)
        VALUES (1, 10000, 5000)
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_database()
    print("Database updated successfully!")