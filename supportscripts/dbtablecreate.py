# Define "db_table_create" Function
def db_table_create(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '2', 'message' : str(error)}

    # Create SQLite Database And "user_details" Table:S3
    try:
        user_details_table_create_db_connection = sqlite3.connect(database_file_path_object)
        user_details_table_create_db_connection.execute('''
            CREATE TABLE IF NOT EXISTS user_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                user_age INTEGER NOT NULL CHECK (user_age BETWEEN 18 AND 60),
                user_email TEXT NOT NULL CHECK (user_email LIKE '%@%'),
                user_address TEXT NOT NULL DEFAULT 'Unknown',
                user_city TEXT NOT NULL DEFAULT 'Unknown',
                user_country TEXT NOT NULL DEFAULT 'Unknown',
                row_inserted_at TEXT NOT NULL
            )
        ''')
        user_details_table_create_db_connection.commit()
        user_details_table_create_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'DB-Table-Create', 'step' : '3', 'message' : str(error)}

    # Return Success:S4
    return {'status' : 'SUCCESS', 'file_name' : 'DB-Table-Create', 'step' : '4', 'message' : 'Table Created Successfully'}