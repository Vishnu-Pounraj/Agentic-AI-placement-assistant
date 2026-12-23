"""Create the MySQL utf8mb4 database (if needed) and all 15 PrepPilot tables."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import URL, create_engine, text
from backend.app.core.config import settings
from backend.app.core.database import Base, engine
import backend.app.models  # noqa: F401  (registers all 15 ORM models on Base.metadata)


def ensure_mysql_database() -> None:
    if settings.DATABASE_URL.startswith("sqlite"):
        return

    server_url = URL.create(
        drivername="mysql+pymysql",
        username=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        query={"charset": "utf8mb4"},
    )
    try:
        tmp_engine = create_engine(server_url, pool_pre_ping=True)
        with tmp_engine.connect() as conn:
            conn.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
            conn.commit()
        tmp_engine.dispose()
        print(f"[OK] Ensured database `{settings.MYSQL_DATABASE}` (utf8mb4_unicode_ci)")
    except Exception as exc:
        print(
            f"[WARN] Could not auto-create DB (may already exist or user lacks CREATE privilege): {exc}"
        )


def init_tables() -> None:
    Base.metadata.create_all(bind=engine)
    table_names = sorted(Base.metadata.tables.keys())
    print(f"[OK] Created/verified {len(table_names)} tables:")
    for name in table_names:
        print(f"     - {name}")


if __name__ == "__main__":
    ensure_mysql_database()
    init_tables()
