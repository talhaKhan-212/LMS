import mysql.connector
try:
    print(f"File: {mysql.connector.__file__}")
except:
    print("File: (none)")
try:
    print(f"Version: {mysql.connector.__version__}")
except:
    print("Version: (none)")
