function createAuditRepository(db) {
    return {
        log: (action) =>
            db.runAsync(
                "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
                [action]
            ),
    };
}

module.exports = { createAuditRepository };
