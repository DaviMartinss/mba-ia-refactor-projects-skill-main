function createAdminController({ reportService }) {
    return {
        async financialReport(_req, res, next) {
            try {
                const report = await reportService.financialReport();
                res.json(report);
            } catch (e) {
                next(e);
            }
        },
    };
}

module.exports = { createAdminController };
