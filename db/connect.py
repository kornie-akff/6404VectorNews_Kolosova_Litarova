from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# генератор сессий
def get_db():
    """FastAPI-зависимость: открывает сессию на запрос, закрывает после ответа."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()