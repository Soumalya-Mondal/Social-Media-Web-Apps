# Define "random_user_generator" Function
def random_user_generator(database_file_path: str, user_count: int) -> dict[str, str]:
    # Importing Python Module:S1
    try:
        from pathlib import Path
    except Exception as error:
        return {'status' : 'ERROR', 'file_name' : 'Random-User-Generator', 'step' : '1', 'message' : str(error)}