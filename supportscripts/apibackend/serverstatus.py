# Define "server_status" Function
def server_status(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Server-Status', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object:S2
    try:
        database_file_path_object = Path(database_file_path)
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Server-Status', 'step' : '2', 'message' : str(error)}

    # Checking Database File Existence:S3
    try:
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Server-Status', 'step' : '3', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Server-Status', 'step' : '3', 'message' : str(error)}

    # Fetching Record Counts From Database Tables:S4
    try:
        server_status_db_connection = sqlite3.connect(database_file_path_object)
        server_status_db_cursor = server_status_db_connection.cursor()

        user_count_row = server_status_db_cursor.execute('SELECT COUNT(*) FROM user_details').fetchone()
        post_count_row = server_status_db_cursor.execute('SELECT COUNT(*) FROM post_details').fetchone()
        mapping_count_row = server_status_db_cursor.execute('SELECT COUNT(*) FROM post_to_user_map').fetchone()
        like_count_row = server_status_db_cursor.execute('SELECT COUNT(*) FROM post_like_map').fetchone()

        server_status_db_connection.close()

        user_count = user_count_row[0] if user_count_row else 0
        post_count = post_count_row[0] if post_count_row else 0
        mapping_count = mapping_count_row[0] if mapping_count_row else 0
        like_count = like_count_row[0] if like_count_row else 0
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Server-Status', 'step' : '4', 'message' : str(error)}

    # Return Success:S5
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Server-Status',
            'step' : '5',
            'message' : f'Server Status: Users={user_count}, Posts={post_count}, Mappings={mapping_count}, Likes={like_count}'
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Server-Status', 'step' : '5', 'message' : str(error)}
