from constants import FAIXAS_DESCONTO
from repositories import pedido_repository


def _calcular_desconto(faturamento):
    for faixa, taxa in FAIXAS_DESCONTO:
        if faturamento > faixa:
            return round(faturamento * taxa, 2)
    return 0.0


def vendas():
    total_pedidos = pedido_repository.contar()
    faturamento = pedido_repository.soma_total()
    pendentes = pedido_repository.contar_por_status("pendente")
    aprovados = pedido_repository.contar_por_status("aprovado")
    cancelados = pedido_repository.contar_por_status("cancelado")
    desconto = _calcular_desconto(faturamento)

    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": desconto,
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": pendentes,
        "pedidos_aprovados": aprovados,
        "pedidos_cancelados": cancelados,
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }
