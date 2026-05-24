const { config } = require('../config');
const { UnauthorizedError } = require('../utils/errors');

function requireAdmin(req, _res, next) {
    const header = req.headers.authorization || '';
    if (!header.startsWith('Bearer ')) return next(new UnauthorizedError());
    const token = header.slice(7);
    if (token !== config.adminToken) return next(new UnauthorizedError());
    next();
}

module.exports = { requireAdmin };
