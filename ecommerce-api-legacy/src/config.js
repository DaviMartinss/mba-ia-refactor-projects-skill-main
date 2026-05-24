const config = {
    port: Number(process.env.PORT) || 3000,
    logLevel: process.env.LOG_LEVEL || 'info',
    adminToken: process.env.ADMIN_TOKEN || 'dev-admin-token',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || 'pk_test_dev_placeholder',
};

module.exports = { config };
