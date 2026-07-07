from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.config import Config

engine = create_engine(Config.DATABASE_URL, future=True)
Session = sessionmaker(bind=engine, future=True)
