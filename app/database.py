import certifi
import mysql.connector
from fastapi import HTTPException
from typing import Generator

from app.config import settings
from app.logger import logger


def get_connection() -> mysql.connector.MySQLConnection:

    try:
        connection = mysql.connector.connect(
             host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            connection_timeout=15,
            ssl_disabled=False,
            ssl_verify_cert=settings.DB_SSL_VERIFY,
            ssl_verify_identity=settings.DB_SSL_VERIFY,
            ssl_ca=settings.DB_SSL_CA or certifi.where()
)
        return connection

    except mysql.connector.Error:
        logger.exception("Database connection failed")
        raise


def get_db() -> Generator[mysql.connector.cursor.MySQLCursorDict, None, None]:
    connection: mysql.connector.MySQLConnection | None = None
    cursor: mysql.connector.cursor.MySQLCursorDict | None = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        yield cursor

    except mysql.connector.Error:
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
