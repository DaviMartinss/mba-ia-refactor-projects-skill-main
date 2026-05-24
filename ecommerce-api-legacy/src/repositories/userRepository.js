function createUserRepository(db) {
    return {
        findByEmail: (email) =>
            db.getAsync("SELECT id, name, email FROM users WHERE email = ?", [email]),

        create: async (name, email, passHash) => {
            const { lastID } = await db.runAsync(
                "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
                [name, email, passHash]
            );
            return lastID;
        },

        deleteById: (id) =>
            db.runAsync("DELETE FROM users WHERE id = ?", [id]),
    };
}

module.exports = { createUserRepository };
