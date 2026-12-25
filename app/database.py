
import mysql.connector
from dotenv import load_dotenv
import os
from fastapi import HTTPException
from typing import Generator
from app.logger import logger

load_dotenv()


def get_connection():

    required_variables = [
        "DB_HOST",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME"
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        logger.error(
            "Missing database configuration: %s",
            ", ".join(missing_variables)
        )
        raise RuntimeError("Database configuration is incomplete")

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        return connection

    except mysql.connector.Error:
        logger.exception("Database connection failed")
        raise
def get_db() -> Generator:
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        yield cursor

    except (mysql.connector.Error, RuntimeError):
        logger.exception("Database service unavailable")

        raise HTTPException(
            status_code=503,
            detail="Database service is currently unavailable"
        )

    finally:
        if cursor is not None:
            try:
                cursor.close()
            except mysql.connector.Error:
                logger.exception("Failed to close database cursor")

        if connection is not None:
            try:
                connection.close()
            except mysql.connector.Error:
                logger.exception("Failed to close database connection")