from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import time
from sqlalchemy.exc import OperationalError

def connect_with_retry():
    retries = 5
    delay = 5
    for i in range(retries):
        try:
            engine = create_engine(settings.MYSQL_URL)
            engine.connect()
            return engine
        except OperationalError:
            if i < retries - 1:
                time.sleep(delay)
            else:
                raise

engine = connect_with_retry()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()