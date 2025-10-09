import os

# Check various possible database configurations
print("=== Database Configuration Check ===")

# Check environment variable
db_url_env = os.getenv("DATABASE_URL")
print(f"DATABASE_URL environment variable: {db_url_env}")

# Check what the database.py file is using
try:
    from app.database.database import SQLALCHEMY_DATABASE_URL
    print(f"database.py uses: {SQLALCHEMY_DATABASE_URL}")
except ImportError as e:
    print(f"Error importing database config: {e}")

# Check what main.py might be using
try:
    from app.main import app
    print("main.py imported successfully")
except ImportError as e:
    print(f"Error importing main.py: {e}")

# List all .db files in the backend directory
import glob
db_files = glob.glob("*.db")
print(f"\nFound database files: {db_files}")

for db_file in db_files:
    import os
    size = os.path.getsize(db_file)
    print(f"  {db_file}: {size} bytes")