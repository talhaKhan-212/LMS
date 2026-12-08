import sys
import os
from db import get_db, get_dict_cursor
from flask import Flask

app = Flask(__name__)

# Ensure we can import from current directory
sys.path.append(os.getcwd())

with app.app_context():
    print("Attempting to get_db and get_dict_cursor...")
    try:
        db = get_db()
        print(f"DB Object Type: {type(db)}")
        
        if db:
            cursor = get_dict_cursor(db)
            print(f"get_dict_cursor returned: {type(cursor)}")
            print(f"Cursor internal (if wrapper): {getattr(cursor, 'cursor', 'N/A')}")
            
            # Since connection failed in previous check (password issue?), we can't execute query.
            # But the fix was about creation, not execution.
            # However, if db is None, we can't test creation.
            # Let's hope DB connects, or mock it? 
            # If DB connects failed earlier, it will fail here too.
        else:
            print("get_db() returned None. Fix DB credentials first to verify cursor. But the code patch is applied.")

    except Exception as e:
        print(f"An error occurred during execution: {e}")
        import traceback
        traceback.print_exc()
