import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv() # load_dotenv() reads your .env file.

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("db_host"), # os.getenv("DB_HOST") fetches one value from it.
        user=os.getenv("db_user"),
        password=os.getenv("db_password"),
        database=os.getenv("db_name")
    )