function createReportService({ reports }) {
    async function financialReport() {
        const rows = await reports.financialRows();
        const byCourse = new Map();

        for (const row of rows) {
            if (!byCourse.has(row.course_id)) {
                byCourse.set(row.course_id, {
                    course: row.course_title,
                    revenue: 0,
                    students: [],
                });
            }
            const bucket = byCourse.get(row.course_id);
            if (row.student_name === null && row.payment_amount === null) continue;

            if (row.payment_status === 'PAID') {
                bucket.revenue += row.payment_amount;
            }
            bucket.students.push({
                student: row.student_name || 'Unknown',
                paid: row.payment_amount ?? 0,
            });
        }

        return Array.from(byCourse.values());
    }

    return { financialReport };
}

module.exports = { createReportService };
