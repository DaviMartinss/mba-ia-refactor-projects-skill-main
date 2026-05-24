const { validateCheckoutBody } = require('../middleware/validation');

function createCheckoutController({ checkoutService }) {
    return {
        async checkout(req, res, next) {
            try {
                const input = validateCheckoutBody(req.body || {});
                const result = await checkoutService.checkout(input);
                res.status(200).json({
                    msg: 'Sucesso',
                    enrollment_id: result.enrollmentId,
                });
            } catch (e) {
                next(e);
            }
        },
    };
}

module.exports = { createCheckoutController };
