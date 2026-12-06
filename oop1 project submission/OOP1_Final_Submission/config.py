"""Environment-backed configuration. No database credentials are hardcoded."""
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class DatabaseConfig:
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    dbname: str = os.getenv("DB_NAME", "student_management_system_db")
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "")

def get_database_config() -> DatabaseConfig:
    cfg = DatabaseConfig()
    if not cfg.password:
        raise RuntimeError("DB_PASSWORD is missing. Configure it in your .env file.")
    return cfg
