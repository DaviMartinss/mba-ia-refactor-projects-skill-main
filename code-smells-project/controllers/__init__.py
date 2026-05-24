from controllers.admin_controller import bp as admin_bp
from controllers.health_controller import bp as health_bp
from controllers.index_controller import bp as index_bp
from controllers.pedido_controller import bp as pedido_bp
from controllers.produto_controller import bp as produto_bp
from controllers.relatorio_controller import bp as relatorio_bp
from controllers.usuario_controller import bp as usuario_bp

ALL_BLUEPRINTS = (
    index_bp,
    produto_bp,
    usuario_bp,
    pedido_bp,
    relatorio_bp,
    health_bp,
    admin_bp,
)
