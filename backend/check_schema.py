from sqlalchemy import create_engine, inspect
from app.database.database import SQLALCHEMY_DATABASE_URL

# Create engine
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Create inspector
inspector = inspect(engine)

# Get table names
tables = inspector.get_table_names()
print("Tables in database:", tables)

# Check polls table structure
if 'polls' in tables:
    columns = inspector.get_columns('polls')
    print("\nPolls table columns:")
    for column in columns:
        print(f"- {column['name']}: {column['type']} (nullable: {column['nullable']})")
else:
    print("Polls table not found")

# Check responses table structure
if 'responses' in tables:
    columns = inspector.get_columns('responses')
    print("\nResponses table columns:")
    for column in columns:
        print(f"- {column['name']}: {column['type']} (nullable: {column['nullable']})")
else:
    print("Responses table not found")