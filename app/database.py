
import mysql.connector
from dotenv import load_dotenv
import os
from fastapi import HTTPException
from typing import Generator

load_dotenv()


def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        return connection

    except mysql.connector.Error as error:
        print(f"Database connection error: {error}")
        raise


def get_db() -> Generator:
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        yield cursor

    except mysql.connector.Error:
        raise HTTPException(
            status_code=503,
            detail="Database service is currently unavailable"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()