const { Router } = require('express');
const { requireAdmin } = require('../middleware/auth');

function createRouter({ checkoutController, adminController, userController }) {
    const router = Router();

    router.get('/health', (_req, res) => res.json({ status: 'ok' }));

    router.post('/api/checkout', checkoutController.checkout);

    router.get('/api/admin/financial-report',
        requireAdmin,
        adminController.financialReport
    );

    router.delete('/api/users/:id',
        requireAdmin,
        userController.deleteUser
    );

    return router;
}

module.exports = { createRouter };
