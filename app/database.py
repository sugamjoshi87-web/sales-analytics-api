
import mysql.connector
from dotenv import load_dotenv
import os

from typing import Generator

load_dotenv()


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


def get_db() -> Generator:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        yield cursor

    finally:
        cursor.close()
        connection.close()
