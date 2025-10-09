import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Use a single, consistent database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
SQLALCHEMY_DATABASE_URL = DATABASE_URL

print(f"Using database: {SQLALCHEMY_DATABASE_URL}")

# Create engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {}
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()