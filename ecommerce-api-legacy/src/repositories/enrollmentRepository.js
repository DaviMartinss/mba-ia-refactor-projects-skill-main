function createEnrollmentRepository(db) {
    return {
        create: async (userId, courseId) => {
            const { lastID } = await db.runAsync(
                "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
                [userId, courseId]
            );
            return lastID;
        },
    };
}

module.exports = { createEnrollmentRepository };
