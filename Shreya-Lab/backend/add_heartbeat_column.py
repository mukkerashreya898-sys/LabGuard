import sqlite3
from config import DATABASE_PATH

connection = sqlite3.connect(str(DATABASE_PATH))

try:
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(systems)")
    columns = [row[1] for row in cursor.fetchall()]

    if "last_heartbeat" not in columns:
        cursor.execute(
            "ALTER TABLE systems ADD COLUMN last_heartbeat DATETIME"
        )
        connection.commit()
        print("Success: last_heartbeat column added.")
    else:
        print("Column already exists. No changes needed.")

finally:
    connection.close()