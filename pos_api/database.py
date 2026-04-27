from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

# ✅ Load environment variables from .env file
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME")

# ✅ Build MySQL connection string
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ✅ Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# ✅ Create session factory
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# ✅ Base class for all models
Base = declarative_base()

# ✅ Function for dependency injection in routes
def get_db():
    """
    Yields a database session for FastAPI routes.
    Closes automatically after the request ends.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
