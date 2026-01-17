import sqlite3
from sqlite3 import Error
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance_data.db")


def create_connection():
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        return conn
    except Error as e:
        print(e)
    return conn

def create_table(conn, create_table_sql):
    try:
        c = conn.cursor()
        c.execute(create_table_sql)
    except Error as e:
        print(e)

def initialize_database():
    database_path = "finance_data.db"

    sql_create_downloads_table = """ CREATE TABLE IF NOT EXISTS transactions (
                                        id integer PRIMARY KEY,
                                        transaction_date text NOT NULL,
                                        description text NOT NULL,
                                        amount real NOT NULL,
                                        category text,
                                        source text NOT NULL
                                    ); """
    
    conn = create_connection()

    if conn is not None:
        create_table(conn, sql_create_downloads_table)
        print("Database and 'downloads' table initialized")

        conn.close()
    else:
        print("Error:. Cannot create database connection")


def add_transaction(transaction_data):
    conn = create_connection()
    if conn:
        sql = ''' INSERT INTO transactions(transaction_date, description, amount, source)
                  VALUES(?,?,?,?) '''
        cur = conn.cursor()
        cur.execute(sql, transaction_data)
        conn.commit()
        conn.close()
        return cur.lastrowid
    return None


if __name__ == '__main__':
    initialize_database()

    
