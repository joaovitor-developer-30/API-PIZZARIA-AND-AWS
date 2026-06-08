from sqlalchemy import create_engine, String, Integer, Boolean, Float, ForeignKey, Column
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy_utils.types import ChoiceType
from rds_psql import Base

# #conexão com o banco de dados SQLite
# db = create_engine("sqlite:///banco.db")

#criando a base para os modelos
#Base = declarative_base()

#criando tabelas e classes para o banco de dados
class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column("id",Integer, primary_key=True, autoincrement=True)
    nome = Column("nome",String,)
    email = Column("email",String, nullable=False)
    senha = Column("senha",String,)
    ativo = Column("ativo",Boolean)
    admin = Column("admin",Boolean, default=False)

    def __init__(self, nome, email, senha, ativo=True, admin=False):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin

#classe para os pedidos
class Pedido(Base):
    # status_pedido = (("pendente", "Pendente"), 
    #                  ("cancelado", "Cancelado"), 
    #                  ("finalizado", "Finalizado")
    #                  )
    
    __tablename__ = "pedidos"
    id = Column("id",Integer, primary_key=True, autoincrement=True)
    status = Column("status",String)
    usuario_id = Column("usuario_id",Integer, ForeignKey("usuarios.id"))
    preco = Column("preco_total",Float)
    itens = relationship("ItensPedido", cascade="all, delete")

    def __init__(self, usuario , status = "pendente" , preco = 0):
        self.status = status
        self.usuario_id = usuario
        self.preco = preco

    def calcular_preco_total(self):
        self.preco = sum(item.preco_unitario * item.quantidade for item in self.itens)

#classe para os itens do pedido
class ItensPedido(Base):
    __tablename__ = "itens_pedido"
    id = Column("id",Integer, primary_key=True, autoincrement=True)
    quantidade = Column("quantidade",Integer)
    sabor = Column("sabor",String)
    tamanho = Column("tamanho",String)
    preco_unitario = Column("preco_unitario",Float)
    pedido = Column("pedido_id",Integer, ForeignKey("pedidos.id"))

    def __init__(self, quantidade, sabor, tamanho, preco_unitario, pedido):
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.preco_unitario = preco_unitario
        self.pedido = pedido

#criaçao banco de dados
#alembic revision --autogenerate -m "Initial Migration"
#alembic upgrade head