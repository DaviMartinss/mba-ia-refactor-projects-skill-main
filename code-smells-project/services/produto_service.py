from middleware.error_handler import NotFoundError
from repositories import produto_repository
from utils.dto import produto_dto
from utils.validators import validate_produto_payload


def listar():
    return [produto_dto(r) for r in produto_repository.listar_todos()]


def buscar(produto_id):
    row = produto_repository.buscar_por_id(produto_id)
    if not row:
        raise NotFoundError("Produto não encontrado")
    return produto_dto(row)


def criar(data):
    payload = validate_produto_payload(data)
    return produto_repository.criar(**payload)


def atualizar(produto_id, data):
    if not produto_repository.buscar_por_id(produto_id):
        raise NotFoundError("Produto não encontrado")
    payload = validate_produto_payload(data)
    produto_repository.atualizar(produto_id, **payload)


def deletar(produto_id):
    if not produto_repository.buscar_por_id(produto_id):
        raise NotFoundError("Produto não encontrado")
    produto_repository.deletar(produto_id)


def pesquisar(termo=None, categoria=None, preco_min=None, preco_max=None):
    rows = produto_repository.buscar(termo, categoria, preco_min, preco_max)
    return [produto_dto(r) for r in rows]
