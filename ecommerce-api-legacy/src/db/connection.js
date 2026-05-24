const sqlite3 = require('sqlite3').verbose();

function createDb() {
    const db = new sqlite3.Database(':memory:');

    db.runAsync = (sql, params = []) => new Promise((resolve, reject) => {
        db.run(sql, params, function (err) {
            if (err) return reject(err);
            resolve({ lastID: this.lastID, changes: this.changes });
        });
    });

    db.getAsync = (sql, params = []) => new Promise((resolve, reject) => {
        db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    });

    db.allAsync = (sql, params = []) => new Promise((resolve, reject) => {
        db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    });

    db.transaction = async (fn) => {
        await db.runAsync('BEGIN TRANSACTION');
        try {
            const result = await fn();
            await db.runAsync('COMMIT');
            return result;
        } catch (e) {
            await db.runAsync('ROLLBACK').catch(() => {});
            throw e;
        }
    };

    return db;
}

module.exports = { createDb };
