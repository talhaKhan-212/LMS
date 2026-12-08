import mysql.connector
from flask import g
import os

# Default configuration (can be overridden by environment variables)
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password') # User needs to update this
DB_NAME = os.environ.get('DB_NAME', 'lms_db')

def get_db():
    if 'db' not in g:
        try:
            g.db = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
            # cursor creation moved to usage/helper to avoid early failure
        except mysql.connector.Error as err:
            print(f"Error connecting to database: {err}")
            return None
    return g.db

def get_dict_cursor(db):
    """
    Returns a cursor that produces dictionaries.
    Handles different database driver capabilities.
    """
    try:
        # Try the standard mysql-connector-python way
        return db.cursor(dictionary=True)
    except TypeError:
        # Fallback for drivers that don't support dictionary=True (like standard MySQLdb or pymysql)
        # In this case we assume standard cursor and we might need to process rows later
        # OR we can try to return a RealDictCursor if it was psycopg2 but this is MySQL.
        # Ideally we want a wrapper that behaves like a dict cursor.
        
        # Simple fallback: return a standard cursor and let the caller handle it (checking typest?)
        # Or better: Attempt to configure it if possible.
        # But for now, let's just return a standard cursor and log warning?
        # A standard cursor will return tuples, breaking 'user["id"]' access.
        # So we MUST return something dict-like.
        
        class DictCursorWrapper:
            def __init__(self, cursor):
                self.cursor = cursor

            def execute(self, query, args=None):
                return self.cursor.execute(query, args)

            def fetchone(self):
                row = self.cursor.fetchone()
                if row is None:
                    return None
                columns = [col[0] for col in self.cursor.description]
                return dict(zip(columns, row))

            def fetchall(self):
                rows = self.cursor.fetchall()
                if not rows:
                    return []
                columns = [col[0] for col in self.cursor.description]
                return [dict(zip(columns, row)) for row in rows]
            
            def close(self):
                self.cursor.close()
                
            def __getattr__(self, name):
                return getattr(self.cursor, name)

        return DictCursorWrapper(db.cursor())

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_db)