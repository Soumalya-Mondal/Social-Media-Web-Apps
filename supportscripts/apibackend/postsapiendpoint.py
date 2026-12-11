# Define "posts_api_endpoint" Function
def posts_api_endpoint(database_file_path: str) -> dict[str, str]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
        import json
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object & Checking Database File Existence:S2
    try:
        database_file_path_object = Path(database_file_path)
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Posts-API-Endpoint', 'step' : '2', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '2', 'message' : str(error)}

    # Fetching Post Details From "post_details" Table:S3
    try:
        posts_api_endpoint_db_connection = sqlite3.connect(database_file_path_object)
        posts_api_endpoint_db_cursor = posts_api_endpoint_db_connection.cursor()
        posts_api_endpoint_db_cursor.execute('''
            SELECT post_id, post_title, post_body
            FROM post_details
        ''')
        posts_details_json = json.dumps([dict(zip(['post_id', 'post_title', 'post_body'], posts_api_endpoint_row)) for posts_api_endpoint_row in posts_api_endpoint_db_cursor.fetchall()])
        posts_api_endpoint_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '3', 'message' : str(error)}

    # Return Success:S4
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Posts-API-Endpoint',
            'step' : '4',
            'message' : posts_details_json
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Posts-API-Endpoint', 'step' : '4', 'message' : str(error)}
