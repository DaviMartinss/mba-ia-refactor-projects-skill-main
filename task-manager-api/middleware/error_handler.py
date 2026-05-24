import logging
from flask import jsonify
from marshmallow import ValidationError
from werkzeug.exceptions import HTTPException

log = logging.getLogger(__name__)


def register(app):
    @app.errorhandler(ValidationError)
    def handle_validation(e):
        return jsonify({'error': 'validation_error', 'details': e.messages}), 400

    @app.errorhandler(HTTPException)
    def handle_http(e):
        return jsonify({'error': e.name, 'message': e.description}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        log.exception('unhandled error')
        return jsonify({'error': 'internal_error', 'message': 'unexpected'}), 500
