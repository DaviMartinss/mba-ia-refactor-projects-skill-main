import logging

log = logging.getLogger(__name__)


def notificar_pedido_criado(pedido_id, usuario_id):
    log.info("notification.pedido_criado pedido_id=%s usuario_id=%s", pedido_id, usuario_id)


def notificar_status_pedido(pedido_id, novo_status):
    if novo_status == "aprovado":
        log.info("notification.pedido_aprovado pedido_id=%s", pedido_id)
    elif novo_status == "cancelado":
        log.info("notification.pedido_cancelado pedido_id=%s", pedido_id)
