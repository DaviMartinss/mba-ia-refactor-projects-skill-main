const { NotFoundError, PaymentDeniedError } = require('../utils/errors');
const { hashPassword } = require('../utils/password');
const paymentService = require('./paymentService');

function createCheckoutService({ db, users, courses, enrollments, payments, audit }) {
    async function resolveOrCreateUser(name, email, plainPassword) {
        const existing = await users.findByEmail(email);
        if (existing) return existing.id;
        const passHash = hashPassword(plainPassword);
        return users.create(name, email, passHash);
    }

    async function checkout({ name, email, password, courseId, cardNumber }) {
        const course = await courses.findActiveById(courseId);
        if (!course) throw new NotFoundError('Curso não encontrado');

        const userId = await resolveOrCreateUser(name, email, password);

        const status = paymentService.authorize(cardNumber);
        if (status === 'DENIED') throw new PaymentDeniedError();

        return db.transaction(async () => {
            const enrollmentId = await enrollments.create(userId, course.id);
            await payments.create(enrollmentId, course.price, status);
            await audit.log(`Checkout curso ${course.id} por ${userId}`);
            return { enrollmentId, courseTitle: course.title };
        });
    }

    return { checkout };
}

module.exports = { createCheckoutService };
