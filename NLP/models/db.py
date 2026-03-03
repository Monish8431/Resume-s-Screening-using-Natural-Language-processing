from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker


DATABASE_URL = "sqlite:///./database.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    from models.resume_result import ResumeResult  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _run_schema_migrations()


def _run_schema_migrations() -> None:
    # Lightweight SQLite migration so existing DBs work after model updates.
    with engine.begin() as conn:
        rows = conn.execute(text("PRAGMA table_info(resume_results)")).fetchall()
        existing_columns = {row[1] for row in rows}
        if "resume_id" not in existing_columns:
            conn.execute(
                text(
                    "ALTER TABLE resume_results "
                    "ADD COLUMN resume_id VARCHAR(100) NOT NULL DEFAULT 'R000'"
                )
            )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
