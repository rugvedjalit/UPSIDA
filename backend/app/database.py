# Backward compatibility wrapper for old database imports
from app.core.database import get_db, engine, DATABASE_URL
from app.shared.base_model import Base
