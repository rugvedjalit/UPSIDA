import os

class Settings:
    PROJECT_NAME: str = "UPSIDA Platform"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@127.0.0.1:5435/upsida"
    )

settings = Settings()
