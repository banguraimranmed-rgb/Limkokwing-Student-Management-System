"""PostgreSQL connection and idempotent schema initialization."""
from contextlib import contextmanager
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
from config import get_database_config

def connect():
    cfg = get_database_config()
    return psycopg2.connect(
        host=cfg.host, port=cfg.port, dbname=cfg.dbname,
        user=cfg.user, password=cfg.password,
        cursor_factory=RealDictCursor
    )

@contextmanager
def get_connection():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_database():
    sql_dir = Path(__file__).with_name("sql")
    scripts = ("01_schema.sql", "02_advanced_features.sql")
    with get_connection() as conn:
        with conn.cursor() as cur:
            for script_name in scripts:
                script_path = sql_dir / script_name
                cur.execute(script_path.read_text(encoding="utf-8"))

if __name__ == "__main__":
    initialize_database()
    print("Database schema initialized successfully.")
