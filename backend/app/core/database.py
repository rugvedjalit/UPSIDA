import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database URL supporting TCP loopback configuration on port 5435
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:postgres@127.0.0.1:5435/upsida"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
