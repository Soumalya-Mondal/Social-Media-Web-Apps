# Define Main Function
if __name__ == '__main__':
    # Importing Python Module:S1
    try:
        import sys
        import os
        from pathlib import Path
        from dotenv import load_dotenv
    except Exception as error:
        print(f'ERROR - [Main:S1] - {str(error)}')

    # Loading Environment Variables From ".env" File:S2
    try:
        load_dotenv()
        USER_COUNT = int(os.getenv('USER_COUNT', '1000'))
    except Exception as error:
        print(f'ERROR - [Main:S2] - {str(error)}')

    # Appending System Path & Importing User-Define Function:S3
    try:
        sys.path.append(str(Path.cwd()))
        from supportscripts.dbtablecreate import db_table_create
        from supportscripts.randomusergenerator import random_user_generator
    except Exception as error:
        print(f'ERROR - [Main:S3] - {str(error)}')

    # Define Folder & File Path:S4
    try:
        parent_folder_path = Path.cwd()
        database_folder_path = Path(parent_folder_path) / 'database'
        database_folder_path.mkdir(parents = True, exist_ok = True)
        database_file_path = Path(database_folder_path) / 'DummySocialMedia.db'
    except Exception as error:
        print(f'ERROR - [Main:S4] - {str(error)}')

    # Calling "db_table_create" Function:S5
    try:
        db_table_create_backend_response = db_table_create(database_file_path = str(database_file_path))
        if db_table_create_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{db_table_create_backend_response['file_name']}:{db_table_create_backend_response['step']}] - {db_table_create_backend_response['message']}")
            sys.exit(1)
        elif db_table_create_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {db_table_create_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Main:S5] - {str(error)}')

    # Calling "random_user_generator" Function:S6
    try:
        random_user_generator_backend_response = random_user_generator(database_file_path = str(database_file_path), user_count = USER_COUNT)
        if random_user_generator_backend_response['status'] == 'ERROR':
            print(f"ERROR - [{random_user_generator_backend_response['file_name']}:{random_user_generator_backend_response['step']}] - {random_user_generator_backend_response['message']}")
            sys.exit(1)
        elif random_user_generator_backend_response['status'] == 'SUCCESS':
            print(f"SUCCESS - {random_user_generator_backend_response['message']}")
    except Exception as error:
        print(f'ERROR - [Main:S6] - {str(error)}')







# from faker import Faker
# import random

# fake = Faker()

# def generate_social_post():

#     # Generate 20-word title
#     title = " ".join(fake.words(nb=20)).capitalize()

#     # Generate 3-5 paragraphs
#     paragraphs = []

#     for _ in range(random.randint(3, 5)):
#         word_count = random.randint(50, 100)

#         words = fake.words(nb=word_count)
#         paragraph = " ".join(words).capitalize() + "."

#         paragraphs.append(paragraph)

#     return {
#         "title": title,
#         "content": "\n\n".join(paragraphs)
#     }


# # Generate only ONE post
# post = generate_social_post()

# print("TITLE:", post["title"])
# print("\nCONTENT:\n", post["content"])