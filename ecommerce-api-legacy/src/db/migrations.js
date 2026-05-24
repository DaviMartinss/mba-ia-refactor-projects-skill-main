const { hashPassword } = require('../utils/password');

async function initSchema(db) {
    await db.runAsync("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)");
    await db.runAsync("CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)");
    await db.runAsync("CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)");
    await db.runAsync("CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)");
    await db.runAsync("CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)");
}

async function seed(db) {
    const leonanHash = hashPassword('leonan-dev-password');
    await db.runAsync(
        "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
        ['Leonan', 'leonan@fullcycle.com.br', leonanHash]
    );
    await db.runAsync(
        "INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)",
        ['Clean Architecture', 997.00, 'Docker', 497.00]
    );
    await db.runAsync("INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)");
    await db.runAsync("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
}

async function bootstrap(db) {
    await initSchema(db);
    await seed(db);
}

module.exports = { bootstrap };
