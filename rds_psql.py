endpoint = 'database-1.csl62wg0qk1z.us-east-1.rds.amazonaws.com'

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = f"postgresql+psycopg2://postgres:280706jv@{endpoint}:5432/testsql"

engine = create_engine(DATABASE_URL)
Sessionlocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()