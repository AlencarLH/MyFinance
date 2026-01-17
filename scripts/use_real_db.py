import os
import shutil

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
REAL_DB = os.path.join(DB_DIR, "finance_data.db")
BACKUP_DB = os.path.join(DB_DIR, "finance_data_REAL.db")

def restore_real():

    if not os.path.exists(BACKUP_DB):
        print("Error: No backup 'finance_data_REAL.db' found. Cannot restore.")
        return

    if os.path.exists(REAL_DB):
        print(f"Removing current active DB (Mock): {REAL_DB}")
        os.remove(REAL_DB)
    
    print(f"Restoring Real Data: {BACKUP_DB} -> {REAL_DB}")
    os.rename(BACKUP_DB, REAL_DB)
    print("Real Data Restored! You can now check your actual finances.")

if __name__ == "__main__":
    restore_real()
