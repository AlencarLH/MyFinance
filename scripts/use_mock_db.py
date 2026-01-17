import os
import shutil

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
REAL_DB = os.path.join(DB_DIR, "finance_data.db")
BACKUP_DB = os.path.join(DB_DIR, "finance_data_REAL.db")
MOCK_SOURCE = os.path.join(DB_DIR, "finance_data_mock.db")

def activate_mock():
    if not os.path.exists(MOCK_SOURCE):
        print("Error: Mock DB not found. Run 'python scripts/generate_mock_db.py' first.")
        return

    if os.path.exists(REAL_DB):
        if os.path.exists(BACKUP_DB):
            print("Warning: A backup 'finance_data_REAL.db' already exists. We will NOT overwrite it to prevent data loss.")
            print("If you are currently on Mock data, run 'use_real_db.py' first.")
            return
        else:
            print(f"Backing up Real Data: {REAL_DB} -> {BACKUP_DB}")
            os.rename(REAL_DB, BACKUP_DB)
    
    print(f"Activating Mock Data: {MOCK_SOURCE} -> {REAL_DB}")
    shutil.copy(MOCK_SOURCE, REAL_DB)
    print("Mock Data Active! You can now run Streamlit or push to Git.")

if __name__ == "__main__":
    activate_mock()
