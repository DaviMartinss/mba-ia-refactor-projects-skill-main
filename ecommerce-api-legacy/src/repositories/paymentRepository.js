function createPaymentRepository(db) {
    return {
        create: (enrollmentId, amount, status) =>
            db.runAsync(
                "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
                [enrollmentId, amount, status]
            ),
    };
}

module.exports = { createPaymentRepository };
