const { ValidationError } = require('../utils/errors');

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_RE = /^\d{13,19}$/;

function validateCheckoutBody(body) {
    const name = body.name ?? body.usr;
    const email = body.email ?? body.eml;
    const password = body.password ?? body.pwd;
    const courseId = body.courseId ?? body.c_id;
    const cardNumber = body.cardNumber ?? body.card;

    const errors = [];
    if (!name || typeof name !== 'string') errors.push('name is required');
    if (!email || !EMAIL_RE.test(email)) errors.push('valid email is required');
    if (!password || typeof password !== 'string' || password.length < 6) {
        errors.push('password must be at least 6 chars');
    }
    if (!courseId || !Number.isInteger(Number(courseId))) errors.push('courseId is required');
    if (!cardNumber || !CARD_RE.test(String(cardNumber))) errors.push('valid cardNumber is required');

    if (errors.length) throw new ValidationError(errors.join('; '));

    return {
        name,
        email,
        password,
        courseId: Number(courseId),
        cardNumber: String(cardNumber),
    };
}

module.exports = { validateCheckoutBody };
