from database import connect

def student_summary(student_id):
    with connect() as con:
        marks = con.execute("""
            SELECT COUNT(*) AS tests,
                   COALESCE(AVG(score*100.0/max_score),0) AS average,
                   COALESCE(MAX(score*100.0/max_score),0) AS best
            FROM assessments WHERE student_id=?
        """, (student_id,)).fetchone()
        attendance = con.execute("""
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END) AS attended
            FROM attendance WHERE student_id=?
        """, (student_id,)).fetchone()
        quizzes = con.execute("""
            SELECT COUNT(*) AS attempts,
                   COALESCE(AVG(score*100.0/NULLIF(total,0)),0) AS average
            FROM quiz_attempts WHERE student_id=?
        """, (student_id,)).fetchone()
        return {
            "tests": marks["tests"],
            "average": round(marks["average"], 1),
            "best": round(marks["best"], 1),
            "attendance": round((attendance["attended"] or 0) * 100 / attendance["total"], 1)
                          if attendance["total"] else 0,
            "quiz_attempts": quizzes["attempts"],
            "quiz_average": round(quizzes["average"], 1)
        }

def subject_performance(student_id=None):
    with connect() as con:
        query = """
            SELECT s.name,AVG(a.score*100.0/a.max_score) AS average
            FROM assessments a JOIN subjects s ON s.id=a.subject_id
        """
        params = ()
        if student_id is not None:
            query += " WHERE a.student_id=?"
            params = (student_id,)
        query += " GROUP BY s.id ORDER BY s.name"
        return con.execute(query, params).fetchall()

def class_overview():
    with connect() as con:
        students = con.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0]
        avg = con.execute("""
            SELECT COALESCE(AVG(score*100.0/max_score),0) FROM assessments
        """).fetchone()[0]
        attendance = con.execute("""
            SELECT CASE WHEN COUNT(*)=0 THEN 0
              ELSE 100.0*SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END)/COUNT(*) END
            FROM attendance
        """).fetchone()[0]
        attempts = con.execute("SELECT COUNT(*) FROM quiz_attempts").fetchone()[0]
        return {"students": students, "average": round(avg,1),
                "attendance": round(attendance,1), "quiz_attempts": attempts}
