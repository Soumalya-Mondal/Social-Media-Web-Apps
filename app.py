# Define Application Entry Point
if __name__ == '__main__':
    # Importing Python Modules:S1
    try:
        import sys
        from pathlib import Path
        from flask import Flask, jsonify
    except Exception as error:
        print(f'ERROR - [App:S1] - {str(error)}')
        raise SystemExit(1)

    # Appending System Path & Importing User-Define Function:S2
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.apibackend.homeroute import home_route
        from supportscripts.apibackend.serverstatus import server_status
    except Exception as error:
        print(f'ERROR - [App:S2] - {str(error)}')
        raise SystemExit(1)

    # Define Folder & File Path:S3
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [App:S3] - {str(error)}')
        raise SystemExit(1)

    # Creating Flask Application:S4
    try:
        app = Flask(__name__)
    except Exception as error:
        print(f'ERROR - [App:S4] - {str(error)}')
        raise SystemExit(1)

    # Defining Home Route "/":S5
    try:
        @app.route('/')
        def home():
            home_route_backend_response = home_route()
            if home_route_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : home_route_backend_response['message']}), 500
            return jsonify({'status' : 'SUCCESS', 'message' : home_route_backend_response['message']}), 200
    except Exception as error:
        print(f'ERROR - [App:S5] - {str(error)}')
        raise SystemExit(1)

    # Defining Status Route "/status":S6
    try:
        @app.route('/status')
        def status():
            server_status_backend_response = server_status(database_file_path = str(database_file_path))
            if server_status_backend_response['status'] == 'ERROR':
                return jsonify({'status' : 'ERROR', 'message' : server_status_backend_response['message']}), 500
            return jsonify({'status' : 'SUCCESS', 'message' : server_status_backend_response['message']}), 200
    except Exception as error:
        print(f'ERROR - [App:S6] - {str(error)}')
        raise SystemExit(1)

    # Running Flask Application:S7
    try:
        app.run(host = '0.0.0.0', port = 5000, debug = True)
    except Exception as error:
        print(f'ERROR - [App:S7] - {str(error)}')
        raise SystemExit(1)