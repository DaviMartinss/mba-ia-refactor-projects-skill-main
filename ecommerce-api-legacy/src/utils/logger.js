const { config } = require('../config');

const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 };
const SENSITIVE_KEYS = ['card', 'cardNumber', 'cc', 'pwd', 'password', 'paymentGatewayKey', 'authorization'];

function redact(obj) {
    if (!obj || typeof obj !== 'object') return obj;
    const out = Array.isArray(obj) ? [] : {};
    for (const [k, v] of Object.entries(obj)) {
        if (SENSITIVE_KEYS.includes(k)) {
            out[k] = '[REDACTED]';
        } else if (v && typeof v === 'object') {
            out[k] = redact(v);
        } else {
            out[k] = v;
        }
    }
    return out;
}

function log(level, payload, msg) {
    if (LEVELS[level] < LEVELS[config.logLevel]) return;
    const entry = {
        ts: new Date().toISOString(),
        level,
        msg,
        ...(payload ? redact(payload) : {}),
    };
    const line = JSON.stringify(entry);
    if (level === 'error') console.error(line);
    else console.log(line);
}

module.exports = {
    debug: (payload, msg) => log('debug', payload, msg),
    info: (payload, msg) => log('info', payload, msg),
    warn: (payload, msg) => log('warn', payload, msg),
    error: (payload, msg) => log('error', payload, msg),
};
