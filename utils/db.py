from typing import Any, Dict, List, Optional, Tuple, Union
import mysql.connector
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
                host, port_str = host_port.split(":")
                port = int(port_str)
            else:
                host, port = host_port, 3306
            
            return mysql.connector.connect(
                user=user,
                password=password,
                host=host,
                port=port,
                database=dbname
            )
        except Exception:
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

def fetch_all(sql: str, params: Optional[Union[Tuple[Any, ...], List[Any]]] = None) -> List[Dict[str, Any]]:
    """
    Execute SELECT query and return all rows as list of dicts.
    """
    try:
        conn = get_conn()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            rows = cursor.fetchall()
            if not rows:
                return []
            result: List[Dict[str, Any]] = []
            for r in rows:
                if isinstance(r, dict):
                    result.append(r)
                else:
                    result.append(dict(r))  # type: ignore
            return result
        finally:
            conn.close()
    except Exception as e:
        print(f"⚠️ Database query warning: {e}")
        return []

def fetch_one(sql: str, params: Optional[Union[Tuple[Any, ...], List[Any]]] = None) -> Optional[Dict[str, Any]]:
    """
    Execute SELECT query and return a single row as dict.
    """
    try:
        conn = get_conn()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            row = cursor.fetchone()
            if row is None:
                return None
            if isinstance(row, dict):
                return row
            return dict(row)  # type: ignore
        finally:
            conn.close()
    except Exception as e:
        print(f"⚠️ Database query warning: {e}")
        return None

def execute(sql: str, params: Optional[Union[Tuple[Any, ...], List[Any]]] = None) -> bool:
    """
    Execute INSERT / UPDATE / DELETE query.
    """
    try:
        conn = get_conn()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, params or ())
            conn.commit()
            return True
        finally:
            conn.close()
    except Exception as e:
        print(f"⚠️ Database execute warning: {e}")
        return False
