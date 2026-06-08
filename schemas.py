from pydantic import BaseModel
from typing import Optional, List


class usuarioschemas(BaseModel):
    nome: str
    email: str
    senha: str
    ativo: Optional[bool]
    
    class Config:
        from_attributes = True

class usuarioschemas_admim(BaseModel):
    nome: str
    email: str
    senha: str
    ativo: Optional[bool]
    admin: Optional[bool]
    
    class Config:
        from_attributes = True

class pedidochemas(BaseModel):
    usuario_id: int
    
    class Config:
        from_attributes = True

class loginschemas(BaseModel):
    email: str
    senha: str
    
    class Config:
        from_attributes = True

class ItensPedidoSchemas(BaseModel):
    quantidade: int
    sabor: str
    tamanho: str
    preco_unitario: float
    
    class Config:
        from_attributes = True

class ResponsePedidoSchemas (BaseModel):
    id: int
    status: str
    preco: float
    itens: List[ItensPedidoSchemas]

    class Config:
        from_attributes = True

