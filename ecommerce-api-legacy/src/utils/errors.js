class AppError extends Error {
    constructor(code, message, status) {
        super(message);
        this.code = code;
        this.status = status;
    }
}

class ValidationError extends AppError {
    constructor(message) { super('validation_error', message, 400); }
}

class NotFoundError extends AppError {
    constructor(message) { super('not_found', message, 404); }
}

class PaymentDeniedError extends AppError {
    constructor(message = 'Pagamento recusado') { super('payment_denied', message, 400); }
}

class UnauthorizedError extends AppError {
    constructor(message = 'missing or invalid token') { super('unauthorized', message, 401); }
}

module.exports = { AppError, ValidationError, NotFoundError, PaymentDeniedError, UnauthorizedError };
