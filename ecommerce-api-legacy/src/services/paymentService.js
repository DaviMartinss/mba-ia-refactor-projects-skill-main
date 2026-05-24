const logger = require('../utils/logger');

function authorize(cardNumber) {
    const approved = typeof cardNumber === 'string' && cardNumber.startsWith('4');
    logger.info({ approved }, 'payment.authorize');
    return approved ? 'PAID' : 'DENIED';
}

module.exports = { authorize };
