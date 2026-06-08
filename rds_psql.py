import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Pega os dados do arquivo .env
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
ENDPOINT = os.getenv("DB_ENDPOINT")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{ENDPOINT}:5432/testsql"

engine = create_engine(DATABASE_URL)
Sessionlocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()