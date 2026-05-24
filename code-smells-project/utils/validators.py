from constants import (
    CATEGORIAS_VALIDAS,
    NOME_PRODUTO_MAX,
    NOME_PRODUTO_MIN,
    STATUS_PEDIDO_VALIDOS,
)


class ValidationError(ValueError):
    pass


def validate_produto_payload(data):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")

    for field in ("nome", "preco", "estoque"):
        if field not in data:
            raise ValidationError(f"{field} é obrigatório")

    nome = data["nome"]
    preco = data["preco"]
    estoque = data["estoque"]
    categoria = data.get("categoria", "geral")

    if not isinstance(nome, str) or not (NOME_PRODUTO_MIN <= len(nome) <= NOME_PRODUTO_MAX):
        raise ValidationError(
            f"Nome deve ter entre {NOME_PRODUTO_MIN} e {NOME_PRODUTO_MAX} caracteres"
        )
    if not isinstance(preco, (int, float)) or preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if not isinstance(estoque, int) or estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if categoria not in CATEGORIAS_VALIDAS:
        raise ValidationError(f"Categoria inválida. Válidas: {list(CATEGORIAS_VALIDAS)}")

    return {
        "nome": nome,
        "descricao": data.get("descricao", ""),
        "preco": preco,
        "estoque": estoque,
        "categoria": categoria,
    }


def validate_status_pedido(status):
    if status not in STATUS_PEDIDO_VALIDOS:
        raise ValidationError("Status inválido")
    return status


def validate_usuario_payload(data):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    nome = data.get("nome", "")
    email = data.get("email", "")
    senha = data.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    return {"nome": nome, "email": email, "senha": senha}


def validate_login_payload(data):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    email = data.get("email", "")
    senha = data.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def validate_pedido_payload(data):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    usuario_id = data.get("usuario_id")
    itens = data.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    for item in itens:
        if "produto_id" not in item or "quantidade" not in item:
            raise ValidationError("Cada item precisa de produto_id e quantidade")
        if not isinstance(item["quantidade"], int) or item["quantidade"] <= 0:
            raise ValidationError("Quantidade inválida")
    return usuario_id, itens
