# Define "page_builder" Function
def page_builder(database_file_path: str, start_post: int, end_post: int) -> dict[str, object]:
    # Importing Python Modules:S1
    try:
        from pathlib import Path
        import sqlite3
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '1', 'message' : str(error)}

    # Creating Database File Path Object & Checking Database File Existence:S2
    try:
        database_file_path_object = Path(database_file_path)
        if not database_file_path_object.exists():
            return {'status' : 'SUCCESS', 'file_name' : 'Page-Builder', 'step' : '2', 'message' : 'Database File Does Not Exist'}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '2', 'message' : str(error)}

    # Validating Post Range Parameters:S3
    try:
        start_post_int = int(start_post)
        end_post_int = int(end_post)
        if start_post_int < 0 or end_post_int < 0:
            return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '3', 'message' : 'Post Range Values Must Be Non-Negative Integers'}
        if start_post_int > end_post_int:
            return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '3', 'message' : 'Start Post Cannot Be Greater Than End Post'}
        post_limit = end_post_int - start_post_int
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '3', 'message' : str(error)}

    # Fetching Post Details From "post_details" Table:S4
    try:
        page_builder_db_connection = sqlite3.connect(database_file_path_object)
        page_builder_db_cursor = page_builder_db_connection.cursor()
        page_builder_db_cursor.execute('''
            SELECT post_id, post_title, post_body
            FROM post_details
            ORDER BY id
            LIMIT ? OFFSET ?
        ''', (post_limit, start_post_int))
        page_builder_rows = page_builder_db_cursor.fetchall()
        page_builder_post_id_list = [page_builder_row[0] for page_builder_row in page_builder_rows]
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '4', 'message' : str(error)}

    # Fetching Author Names From "post_to_user_map" And "user_details" Tables:S5
    try:
        page_builder_author_dict = {}
        if page_builder_post_id_list:
            page_builder_db_cursor.execute('''
                SELECT
                    m.post_id,
                    u.user_name
                FROM post_to_user_map AS m
                JOIN user_details AS u ON u.user_id = m.user_id
                WHERE m.post_id IN ({placeholders})
            '''.format(placeholders = ','.join('?' * len(page_builder_post_id_list))), page_builder_post_id_list)
            page_builder_author_rows = page_builder_db_cursor.fetchall()
            page_builder_author_dict = {page_builder_author_row[0] : page_builder_author_row[1] for page_builder_author_row in page_builder_author_rows}
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '5', 'message' : str(error)}

    # Fetching Like And Dislike Counts From "post_like_map" Table:S6
    try:
        page_builder_like_count_dict = {page_builder_post_id : 0 for page_builder_post_id in page_builder_post_id_list}
        page_builder_dislike_count_dict = {page_builder_post_id : 0 for page_builder_post_id in page_builder_post_id_list}

        if page_builder_post_id_list:
            page_builder_db_cursor.execute('''
                SELECT
                    post_id,
                    like_status,
                    COUNT(*)
                FROM post_like_map
                WHERE post_id IN ({placeholders})
                GROUP BY post_id, like_status
            '''.format(placeholders = ','.join('?' * len(page_builder_post_id_list))), page_builder_post_id_list)
            page_builder_reaction_rows = page_builder_db_cursor.fetchall()
            for page_builder_reaction_row in page_builder_reaction_rows:
                if page_builder_reaction_row[1] == 'Like':
                    page_builder_like_count_dict[page_builder_reaction_row[0]] = page_builder_reaction_row[2]
                elif page_builder_reaction_row[1] == 'DisLiKe':
                    page_builder_dislike_count_dict[page_builder_reaction_row[0]] = page_builder_reaction_row[2]
        page_builder_db_connection.close()
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '6', 'message' : str(error)}

    # Building Posts Data List:S7
    try:
        page_builder_posts_list = []
        for page_builder_row in page_builder_rows:
            page_builder_post_id = page_builder_row[0]
            page_builder_posts_list.append({
                'post_id' : page_builder_post_id,
                'author_name' : page_builder_author_dict.get(page_builder_post_id, 'Unknown'),
                'post_title' : page_builder_row[1],
                'post_body' : page_builder_row[2],
                'like_count' : page_builder_like_count_dict.get(page_builder_post_id, 0),
                'dislike_count' : page_builder_dislike_count_dict.get(page_builder_post_id, 0)
            })
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '7', 'message' : str(error)}

    # Return Success:S8
    try:
        return {
            'status' : 'SUCCESS',
            'file_name' : 'Page-Builder',
            'step' : '8',
            'message' : page_builder_posts_list
        }
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Page-Builder', 'step' : '8', 'message' : str(error)}
