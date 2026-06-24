import os
import mysql.connector
from mysql.connector import Error

from config import DATABASE_URL, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME

def get_conn():
    """
    Create and return a MySQL database connection.
    Parses DATABASE_URL or uses individual config settings.
    """
    db_url = DATABASE_URL
    
    # Simple manual parsing for mysql://user:pass@host:port/dbname
    if db_url and db_url.startswith("mysql://"):
        try:
            # Strip prefix
            url = db_url[8:]
            # Splitting by @ to separate credentials
            creds, rest = url.split("@")
            user, password = creds.split(":")
            # Splitting rest to separate host/port and database
            host_port, dbname = rest.split("/")
            if ":" in host_port:
                host, port = host_port.split(":")
            else:
                host, port = host_port, 3306
            
            return mysql.connector.connect(
                user=user,
                password=password,
                host=host,
                port=int(port),
                database=dbname
            )
        except Exception as e:
            # If parsing fails or parts are missing, fall back to components
            pass
    
    # Fallback to individual components
    return mysql.connector.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME
    )

def fetch_all(sql, params=None):
    """
    Execute SELECT query and return all rows as list of dicts.
    """
    conn = get_conn()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchall()
    finally:
        conn.close()

def fetch_one(sql, params=None):
    """
    Execute SELECT query and return a single row as dict.
    """
    conn = get_conn()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchone()
    finally:
        conn.close()

def execute(sql, params=None):
    """
    Execute INSERT / UPDATE / DELETE query.
    """
    conn = get_conn()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()
    finally:
        conn.close()

