const logger = require('../utils/logger');
const { AppError } = require('../utils/errors');

function errorHandler(err, _req, res, _next) {
    if (err instanceof AppError) {
        return res.status(err.status).json({
            error: { code: err.code, message: err.message },
        });
    }
    logger.error({ err: { message: err.message, stack: err.stack } }, 'unhandled_error');
    return res.status(500).json({
        error: { code: 'internal_error', message: 'unexpected' },
    });
}

function notFoundHandler(_req, res) {
    res.status(404).json({ error: { code: 'not_found', message: 'route not found' } });
}

module.exports = { errorHandler, notFoundHandler };
