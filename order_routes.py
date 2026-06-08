from fastapi import APIRouter, Depends, HTTPException, status
from dependecies import verifica_token, pegar_sessao
from sqlalchemy.orm import Session
from schemas import pedidochemas, ItensPedidoSchemas, ResponsePedidoSchemas
from models import Pedido, Usuario , ItensPedido
from typing import List

order_router = APIRouter(prefix="/orders", tags=["orders"],dependencies=[Depends(verifica_token)])

@order_router.get("/")
async def pedidos():
    return {"message": "Você acessou os pedidos!"}

@order_router.post("/pedido")
async def criar_pedido(pedidoschemas: pedidochemas, session: Session = Depends(pegar_sessao)):
    novo_pedido = Pedido(usuario = pedidoschemas.usuario_id)
    session.add(novo_pedido)
    session.commit()
    return {"message": f"Pedido criado com sucesso! id do pedido: {novo_pedido.id}"}

@order_router.get("/pedido/cancelar/{id_pedido}")
async def cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail="Pedido não encontrado!") 
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(status_code=400, detail="Você não tem permissão para cancelar este pedido!")
    pedido.status = "CANCELADO"
    session.commit()
    return {"message": f"Pedido número: {pedido.id} cancelado com sucesso!", "pedido": pedido}

# @order_router.get("/pedido/checar-cancelamento/{id_pedido}")
# async def checar_cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao)):
#     pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
#     if not pedido:
#         raise HTTPException(status_code=404, detail="Pedido não encontrado!")
#     if pedido.status == "CANCELADO":
#          raise HTTPException(status_code=400, detail="Pedido já cancelado!")
#     else:
#         return {"message": f"Pedido número: {pedido.id} não está cancelado! voltar na funcao cancelar pedido!", "pedido": pedido}

@order_router.get("/listar")
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
    if not usuario.admin:
        raise HTTPException(status_code=403, detail="Você não tem permissão para listar todos os pedidos!")
    else:
        pedidos = session.query(Pedido).all()
        return {"itenspedido": len(pedidos), "pedidos": pedidos}
    
@order_router.post("/pedido/adcionar-item/{id_pedido}")
async def adicionar_pedido(id_pedido: int, item_pedido_schema: ItensPedidoSchemas, session: Session = Depends(pegar_sessao), 
                           usuario: Usuario = Depends(verifica_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado!")
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(status_code=401, detail="Você não tem permissão para adcionar itens a este pedido!")
    item_pedido = ItensPedido(item_pedido_schema.quantidade, item_pedido_schema.sabor, 
                              item_pedido_schema.tamanho, item_pedido_schema.preco_unitario, id_pedido)
    session.add(item_pedido) 
    pedido.calcular_preco_total()
    session.commit()
    return {"message": f"Item criado com sucesso: {id_pedido}!", "item_id": item_pedido.id, "preço total do pedido": pedido.preco}

@order_router.post("/pedido/remover-item/{id_item_pedido}")
async def remover_item_pedido(id_item_pedido: int, session: Session = Depends(pegar_sessao), 
                              usuario: Usuario = Depends(verifica_token)):
    item_pedido = session.query(ItensPedido).filter(ItensPedido.id == id_item_pedido).first()
    pedido = session.query(Pedido).filter(Pedido.id == item_pedido.pedido).first()
    if not item_pedido:
        raise HTTPException(status_code=400, detail="Item do pedido não encontrado!")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para remover itens deste pedido!")
    session.delete(item_pedido)
    pedido.calcular_preco_total()
    session.commit()
    return {"message": f"Item do pedido número: {id_item_pedido} removido com sucesso!", "itenspedido": len(pedido.itens), "pedido": pedido}

@order_router.get("/pedido/finalizar/{id_pedido}")
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado!")
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(status_code=403, detail="Você não tem permissão para cancelar este pedido!")
    pedido.status = "FINALIZADO"
    session.commit()
    return {"message": f"Pedido número: {pedido.id} finalizado com sucesso!", "pedido": pedido}

#@order_router.get("/pedido/checar-finalizacao/{id_pedido}")
# async def checar_cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao)):
#     pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
#     if not pedido:
#         raise HTTPException(status_code=404, detail="Pedido não encontrado!")
#     if pedido.status == "FINALIZADO":
#          raise HTTPException(status_code=400, detail="Pedido já finalizado!")
#     else:
#         return {"message": f"Pedido número: {pedido.id} não está finalizado! voltar na funcao finalizar pedido!", "pedido": pedido}

@order_router.get("/pedido/{id_pedido}")
async def  vizualiazar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado!")
    if not usuario.admin and usuario.id != pedido.usuario_id:
        raise HTTPException(status_code=403, detail="Você não tem permissão para cancelar este pedido!")
    return {" quanridade,itenspedido": len(pedido.itens), "pedido": pedido}

@order_router.get("/listar/pedidos-usuario", response_model= list[ResponsePedidoSchemas])
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verifica_token)):
    pedidos = session.query(Pedido).filter(Pedido.usuario_id == usuario.id).all()
    return pedidos
    

