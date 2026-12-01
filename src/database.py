from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config.settings import get_settings

settings = get_settings()
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from src.models.entities import Base as ModelBase
    ModelBase.metadata.create_all(bind=engine)
    if settings.database_url.startswith("sqlite"):
        with engine.begin() as connection:
            columns = {
                row[1]
                for row in connection.exec_driver_sql("PRAGMA table_info(produtos)").fetchall()
            }
            migrations = {
                "validade": "VARCHAR DEFAULT ''",
                "embalagem_qtd": "INTEGER DEFAULT 1",
                "imagem_url": "VARCHAR DEFAULT ''",
                "created_at": "DATETIME",
            }
            for column, column_type in migrations.items():
                if column not in columns:
                    connection.exec_driver_sql(
                        f"ALTER TABLE produtos ADD COLUMN {column} {column_type}"
                    )
