from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine(
    "postgresql+psycopg://postgres:2607@localhost:5432/savdoai_db",
    echo=True
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def test_connection():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))