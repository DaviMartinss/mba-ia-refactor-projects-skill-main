import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from utils.validators import ValidationError

log = logging.getLogger(__name__)


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass


def register(app):
    @app.errorhandler(ValidationError)
    def _validation(e):
        return jsonify({"error": {"code": "validation_error", "message": str(e)}}), 400

    @app.errorhandler(NotFoundError)
    def _notfound(e):
        return jsonify({"error": {"code": "not_found", "message": str(e)}}), 404

    @app.errorhandler(ConflictError)
    def _conflict(e):
        return jsonify({"error": {"code": "conflict", "message": str(e)}}), 409

    @app.errorhandler(HTTPException)
    def _http(e):
        return (
            jsonify({"error": {"code": e.name, "message": e.description}}),
            e.code,
        )

    @app.errorhandler(Exception)
    def _unexpected(e):
        log.exception("unhandled error")
        return (
            jsonify({"error": {"code": "internal_error", "message": "unexpected error"}}),
            500,
        )
