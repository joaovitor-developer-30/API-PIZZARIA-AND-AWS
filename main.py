# usar para rodar minha api - execuatr no terminal - uvicorn main:app --reload
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
#importar o contexto de criptografia para senhas
from passlib.context import CryptContext
#importar o load_dotenv para carregar as variáveis de ambiente do arquivo .env
from dotenv import load_dotenv
#importar o os para acessar as variáveis de ambiente
import os
#importar o OAuth2PasswordBearer para autenticação
from fastapi.security import OAuth2PasswordBearer
#
from swagger_config import custom_openapi
from rds_psql import engine, Base

#carrega as variáveis de ambiente do arquivo .env estando no mesmo diretório do main.py
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

app = FastAPI()


Base.metadata.create_all(bind=engine)

@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "Conexão bem-sucedida com o AWS RDS!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root():
    return {"message": "connected to AWS RDS PostgreSQL!"}

app.openapi = lambda: custom_openapi(app)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oathe2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login-form")

from auth_routes import auth_router
from order_routes import order_router

app.include_router(auth_router)
app.include_router(order_router)


