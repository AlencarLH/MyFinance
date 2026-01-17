import os
from email_connection.credentials import get_credentials
from email_connection.retrieve_emails import retrieve_emails
from database.db_manager import initialize_database
from csv_processor import process_csv_file
from llm_categorizer import categorize_transactions

DOWNLOAD_FOLDER = "data_from_email"


def main():
    initialize_database()
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    # conectando ao email
    creds = get_credentials()

    if not creds:
       print("Could not log in. Exiting.")
       return
        
    print("Successfully connected to your Google Account!")

    # recuperando emails
    retrieve_emails(creds,DOWNLOAD_FOLDER)
    
    process_csv_file(DOWNLOAD_FOLDER)

    categorize_transactions()



if __name__ == '__main__':
    main()