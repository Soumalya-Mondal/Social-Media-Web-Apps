# Define Application Entry Point
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        import json
        from pathlib import Path
        from flask import Flask, jsonify, Response, render_template, send_from_directory, request
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')

    # Appending System Path & Importing User-Define Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.apibackend.usersapiendpoint import users_api_endpoint
        from supportscripts.apibackend.postsapiendpoint import posts_api_endpoint
        from supportscripts.apibackend.reactionsapiendpoint import reactions_api_endpoint
        from supportscripts.pagebuilder import page_builder
    except Exception as error:
        print(f'ERROR - [App:S2] - {str(error)}')

    # Define Folder & File Path:S3
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [App:S3] - {str(error)}')

    # Loading Flask Templates And Static Watch Path:S4
    try:
        parent_folder_path = Path.cwd()
        template_folder_path = str(Path(parent_folder_path) / 'templates')
        static_folder_path = str(Path(parent_folder_path) / 'templates' / 'static')
    except Exception as error:
        print(f'ERROR - [App:S4] - {str(error)}')

    # Creating Flask Application:S5
    try:
        app = Flask(__name__, template_folder = template_folder_path, static_folder = static_folder_path, static_url_path = '/static')
    except Exception as error:
        print(f'ERROR - [App:S5] - {str(error)}')

    # Defining Home Route "/":S6
    try:
        @app.route('/')
        def home():
            return render_template('index.html')
    except Exception as error:
        print(f'ERROR - [App:S6] - {str(error)}')

    # Defining Static Routes For Templates-Static Folder:S7
    try:
        @app.route('/static/style/<path:filename>')
        def static_style(filename):
            return send_from_directory(str(Path(parent_folder_path) / 'templates' / 'static' / 'style'), filename)
        @app.route('/static/script/<path:filename>')
        def static_script(filename):
            return send_from_directory(str(Path(parent_folder_path) / 'templates' / 'static' / 'script'), filename)
    except Exception as error:
        print(f'ERROR - [App:S7] - {str(error)}')

    # Defining Users Route "/api/users":S8
    try:
        @app.route('/api/users')
        def status():
            users_api_endpoint_backend_response = users_api_endpoint(database_file_path = str(database_file_path))
            if users_api_endpoint_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : users_api_endpoint_backend_response['message']}), 500
            users_api_response_dict = {'status' : 'SUCCESS', 'users' : json.loads(users_api_endpoint_backend_response['message'])}
            return Response(json.dumps(users_api_response_dict), status = 200, mimetype = 'application/json')
    except Exception as error:
        print(f'ERROR - [App:S8] - {str(error)}')

    # Defining Posts Route "/api/posts":S9
    try:
        @app.route('/api/posts')
        def posts():
            posts_api_endpoint_backend_response = posts_api_endpoint(database_file_path = str(database_file_path))
            if posts_api_endpoint_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : posts_api_endpoint_backend_response['message']}), 500
            posts_api_response_dict = {'status' : 'SUCCESS', 'posts' : json.loads(posts_api_endpoint_backend_response['message'])}
            return Response(json.dumps(posts_api_response_dict), status = 200, mimetype = 'application/json')
    except Exception as error:
        print(f'ERROR - [App:S9] - {str(error)}')

    # Defining Paginated Posts Route "/api/posts_page":S10
    try:
        @app.route('/api/posts_page')
        def posts_page():
            page_number = request.args.get('page', 1, type = int)
            posts_per_page = 50
            start_post = (page_number - 1) * posts_per_page
            end_post = start_post + posts_per_page

            page_builder_backend_response = page_builder(
                database_file_path = str(database_file_path),
                start_post = start_post,
                end_post = end_post
            )
            if page_builder_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : page_builder_backend_response['message']}), 500

            total_posts = 0
            try:
                import sqlite3
                posts_page_db_connection = sqlite3.connect(str(database_file_path))
                posts_page_db_cursor = posts_page_db_connection.cursor()
                posts_page_db_cursor.execute('SELECT COUNT(*) FROM post_details')
                total_posts = posts_page_db_cursor.fetchone()[0]
                posts_page_db_connection.close()
            except Exception as count_error:
                return jsonify({'status' : 'ERROR', 'message' : str(count_error)}), 500

            total_pages = (total_posts + posts_per_page - 1) // posts_per_page
            posts_html = render_template('posts_page.html', posts = page_builder_backend_response['message'])
            return jsonify({
                'status' : 'SUCCESS',
                'posts_html' : posts_html,
                'current_page' : page_number,
                'total_pages' : total_pages,
                'total_posts' : total_posts
            }), 200
    except Exception as error:
        print(f'ERROR - [App:S10] - {str(error)}')

    # Defining Reactions Route "/api/reactions/<post_id>/<status>":S11
    try:
        @app.route('/api/reactions/<path:post_id>/<status>')
        def reactions(post_id, status):
            reactions_api_endpoint_backend_response = reactions_api_endpoint(
                database_file_path = str(database_file_path),
                post_id = post_id,
                reaction_status = status
            )
            if reactions_api_endpoint_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : reactions_api_endpoint_backend_response['message']}), 500
            reactions_api_response_dict = {'status' : 'SUCCESS', 'users' : json.loads(reactions_api_endpoint_backend_response['message'])}
            return Response(json.dumps(reactions_api_response_dict), status = 200, mimetype = 'application/json')
    except Exception as error:
        print(f'ERROR - [App:S11] - {str(error)}')

    # Running Flask Application:S12
    try:
        app.run(host = '0.0.0.0', port = 5000, debug = True, use_reloader = True)
    except Exception as error:
        print(f'ERROR - [App:S12] - {str(error)}')