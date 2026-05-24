const crypto = require('crypto');

const SCRYPT_KEYLEN = 64;
const SALT_BYTES = 16;

function hashPassword(plain) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const derived = crypto.scryptSync(plain, salt, SCRYPT_KEYLEN).toString('hex');
    return `scrypt$${salt}$${derived}`;
}

function verifyPassword(plain, stored) {
    if (!stored || !stored.startsWith('scrypt$')) return false;
    const [, salt, expected] = stored.split('$');
    const derived = crypto.scryptSync(plain, salt, SCRYPT_KEYLEN).toString('hex');
    const a = Buffer.from(derived, 'hex');
    const b = Buffer.from(expected, 'hex');
    return a.length === b.length && crypto.timingSafeEqual(a, b);
}

module.exports = { hashPassword, verifyPassword };
