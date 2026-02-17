from dataclasses import dataclass
import os

@dataclass
class Settings:
    db_url: str = os.getenv("DATABASE_URL", "postgresql+psycopg://f1:f1@localhost:5432/f1")
    api_base_primary: str = os.getenv("API_BASE_PRIMARY", "http://api.jolpi.ca/ergast/f1")
    api_base_fallback: str = os.getenv("API_BASE_FALLBACK", "https://ergast.com/api/f1")
    api_limit: int = int(os.getenv("API_LIMIT", 1000))

settings = Settings()
