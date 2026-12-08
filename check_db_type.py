import sys
import os
from db import get_db
from flask import Flask

app = Flask(__name__)

# Ensure we can import from current directory
sys.path.append(os.getcwd())

with app.app_context():
    print("Attempting to get_db...")
    try:
        db = get_db()
        print(f"DB Object Type: {type(db)}")
        if db:
            print(f"DB Class: {db.__class__}")
            print(f"DB Module: {db.__class__.__module__}")
            
            # Check cursor method
            if hasattr(db, 'cursor'):
                try:
                    import inspect
                    print(f"Cursor signature: {inspect.signature(db.cursor)}")
                except Exception as sig_err:
                    print(f"Could not get signature: {sig_err}")

                try:
                    cursor = db.cursor(dictionary=True)
                    print("Cursor creation with dictionary=True SUCCESS")
                    print(f"Cursor Type: {type(cursor)}")
                except TypeError as e:
                    print(f"Cursor creation FAILED with TypeError: {e}")
                except Exception as e:
                    print(f"Cursor creation FAILED with {type(e)}: {e}")
            else:
                print("DB object has no 'cursor' method")
        else:
            print("get_db() returned None (connection probably failed, check your DB credentials in db.py or env vars)")
            
    except Exception as e:
        print(f"An error occurred during execution: {e}")
        import traceback
        traceback.print_exc()
