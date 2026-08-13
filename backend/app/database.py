from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "cybershield.db"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass


def _ensure_columns():
    """Small development-safe schema compatibility layer.

    SQLAlchemy create_all() only creates missing tables; it does not add new
    columns to an existing SQLite table. Keep existing data and add columns
    introduced by newer model versions when needed.
    """
    from . import models
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    with engine.begin() as conn:
        for table_name, table in Base.metadata.tables.items():
            if table_name not in inspector.get_table_names():
                continue
            existing = {c["name"] for c in inspector.get_columns(table_name)}
            for column in table.columns:
                if column.name in existing:
                    continue
                # SQLite ALTER TABLE ADD COLUMN needs a simple SQL type and a
                # safe nullable/default definition for existing rows.
                sql_type = column.type.compile(dialect=engine.dialect)
                default = " DEFAULT 0" if sql_type.upper() in {"INTEGER", "BIGINT", "FLOAT", "REAL"} else " DEFAULT ''" if sql_type.upper().startswith("VARCHAR") else ""
                conn.execute(text(f'ALTER TABLE "{table_name}" ADD COLUMN "{column.name}" {sql_type}{default}'))


def init_db():
    from . import models  # noqa: F401
    _ensure_columns()
