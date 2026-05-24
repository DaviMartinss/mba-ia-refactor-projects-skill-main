const express = require('express');
const { config } = require('./config');
const logger = require('./utils/logger');
const { createDb } = require('./db/connection');
const { bootstrap } = require('./db/migrations');

const { createUserRepository } = require('./repositories/userRepository');
const { createCourseRepository } = require('./repositories/courseRepository');
const { createEnrollmentRepository } = require('./repositories/enrollmentRepository');
const { createPaymentRepository } = require('./repositories/paymentRepository');
const { createAuditRepository } = require('./repositories/auditRepository');
const { createReportRepository } = require('./repositories/reportRepository');

const { createCheckoutService } = require('./services/checkoutService');
const { createReportService } = require('./services/reportService');
const { createUserService } = require('./services/userService');

const { createCheckoutController } = require('./controllers/checkoutController');
const { createAdminController } = require('./controllers/adminController');
const { createUserController } = require('./controllers/userController');

const { createRouter } = require('./routes');
const { errorHandler, notFoundHandler } = require('./middleware/errorHandler');

async function buildApp() {
    const db = createDb();
    await bootstrap(db);

    const users = createUserRepository(db);
    const courses = createCourseRepository(db);
    const enrollments = createEnrollmentRepository(db);
    const payments = createPaymentRepository(db);
    const audit = createAuditRepository(db);
    const reports = createReportRepository(db);

    const checkoutService = createCheckoutService({ db, users, courses, enrollments, payments, audit });
    const reportService = createReportService({ reports });
    const userService = createUserService({ users });

    const checkoutController = createCheckoutController({ checkoutService });
    const adminController = createAdminController({ reportService });
    const userController = createUserController({ userService });

    const app = express();
    app.use(express.json());
    app.use(createRouter({ checkoutController, adminController, userController }));
    app.use(notFoundHandler);
    app.use(errorHandler);

    return { app, db };
}

async function main() {
    const { app } = await buildApp();
    app.listen(config.port, () => {
        logger.info({ port: config.port }, 'server.started');
    });
}

if (require.main === module) {
    main().catch((err) => {
        logger.error({ err: { message: err.message, stack: err.stack } }, 'server.boot_failed');
        process.exit(1);
    });
}

module.exports = { buildApp };
