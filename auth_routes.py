from fastapi import APIRouter, Depends, HTTPException
from models import Usuario
from dependecies import pegar_sessao, verifica_token
from main import bcrypt_context, ALGORITHM, access_token_expire_minutes, SECRET_KEY
from schemas import usuarioschemas, loginschemas, usuarioschemas_admim
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from fastapi.security import OAuth2PasswordRequestForm

auth_router = APIRouter(prefix="/auth", tags=["auth"])

def crias_token(id_usuario, duracao_token = timedelta(minutes=access_token_expire_minutes)):
    data_expiracao = datetime.now(timezone.utc) + duracao_token
    dict_info = {"sub": str(id_usuario), "exp": data_expiracao}
    jwt_token = jwt.encode(dict_info, SECRET_KEY, ALGORITHM)
    return jwt_token

def autentica_usuario(email, senha, session):
    usuario = session.query(Usuario).filter(Usuario.email == email).first()
    if not usuario:
        return False
    if not bcrypt_context.verify(senha, usuario.senha):
        return False
    return usuario

@auth_router.get("/")
async def home():
    return {"message": "você acessou a rota de autenticação!", "autenticação": False}
    
@auth_router.post("/criar-conta")
async def criar_conta(usuarioschemas: usuarioschemas, session: Session = Depends(pegar_sessao)):
    """**Cria uma nova conta de usuário no sistema.**
    
    Este endpoint recebe os dados do usuário, valida o e-mail,
    criptografa a senha e salva o registro ativo no banco de dados.
    """
    usuario = session.query(Usuario).filter(Usuario.email == usuarioschemas.email).first()
    if usuario:
        raise HTTPException(status_code=400, detail="Email já cadastrado!")
    else:
        senha_criptografada = bcrypt_context.hash(usuarioschemas.senha)
        novo_usuario = Usuario(usuarioschemas.nome, usuarioschemas.email, senha_criptografada, usuarioschemas.ativo)
        session.add(novo_usuario)
        session.commit()
        return {"message": f"Conta criada com sucesso! {usuarioschemas.email}"}

# @auth_router.post("/criar-admim")
# async def criar_conta_admim(usuarioschemas: usuarioschemas_admim, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
#     if not usuario.admin:
#         raise HTTPException(status_code=403, detail="Você não tem permissão para criar um administrador!")
#     usuario = session.query(Usuario).filter(Usuario.email == usuarioschemas.email).first()
#     if usuario:
#         raise HTTPException(status_code=400, detail="Email já cadastrado!")
#     else:
#         senha_criptografada = bcrypt_context.hash(usuarioschemas.senha)
#         novo_usuario = Usuario(usuarioschemas.nome, usuarioschemas.email, senha_criptografada, usuarioschemas.ativo, usuarioschemas.admin)
#         session.add(novo_usuario)
#         session.commit()
#         return {"message": f"Conta admim criada com sucesso! {usuarioschemas.email}"}

@auth_router.post("/login")
async def login(loginschemas: loginschemas, session: Session = Depends(pegar_sessao)):
    usuario = autentica_usuario(loginschemas.email, loginschemas.senha, session)
    if not usuario:
        raise HTTPException(status_code=400, detail="Email ou senha incorretos!")
    else:
        access_token = crias_token(usuario.id)
        refresh_token = crias_token(usuario.id, duracao_token=timedelta(days=7))
        return {"message": "Login bem-sucedido!", "access_token": access_token, 
                "refresh_token": refresh_token, "token_type": "bearer"}
    
@auth_router.post("/login-form")
async def login_form(dados_formulario:OAuth2PasswordRequestForm = Depends(), session: Session = Depends(pegar_sessao)):
    usuario = autentica_usuario(dados_formulario.username, dados_formulario.password, session)
    if not usuario:
        raise HTTPException(status_code=400, detail="Email ou senha incorretos!")
    else:
        access_token = crias_token(usuario.id)
        return {"message": "Login bem-sucedido!", "access_token": access_token, "token_type": "bearer"}

@auth_router.get("/refresh")
async def user_refresh_token(usuario: Usuario = Depends(verifica_token)):
    access_token = crias_token(usuario.id)
    return {"message": "Login bem-sucedido!", "access_token": access_token, "token_type": "bearer"}