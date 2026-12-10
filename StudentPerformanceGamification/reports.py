import csv
from pathlib import Path
from database import connect
from analytics import student_summary, subject_performance

def export_students_csv(path):
    with connect() as con, open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Student","Username","Email","Average (%)","Attendance (%)","XP"])
        rows = con.execute("""
            SELECT u.id,u.full_name,u.username,u.email,
              COALESCE((SELECT AVG(a.score*100.0/a.max_score) FROM assessments a WHERE a.student_id=u.id),0) avg,
              COALESCE((SELECT 100.0*SUM(CASE WHEN at.status IN ('Present','Late') THEN 1 ELSE 0 END)/COUNT(*)
                        FROM attendance at WHERE at.student_id=u.id),0) attendance,
              COALESCE((SELECT SUM(x.points) FROM xp_transactions x WHERE x.student_id=u.id),0) xp
            FROM users u WHERE u.role='student' ORDER BY u.full_name
        """).fetchall()
        for r in rows:
            writer.writerow([r["full_name"],r["username"],r["email"],
                             round(r["avg"],1),round(r["attendance"] or 0,1),r["xp"]])

def export_student_pdf(student_id, path):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError as exc:
        raise RuntimeError("Install reportlab with: pip install reportlab") from exc
    with connect() as con:
        student = con.execute("SELECT full_name,username,email FROM users WHERE id=?",
                              (student_id,)).fetchone()
        marks = con.execute("""
            SELECT s.name,a.title,a.assessment_date,a.score,a.max_score
            FROM assessments a JOIN subjects s ON s.id=a.subject_id
            WHERE a.student_id=? ORDER BY a.assessment_date DESC
        """,(student_id,)).fetchall()
    summary = student_summary(student_id)
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(path), pagesize=A4)
    story = [Paragraph("Student Performance Report", styles["Title"]),
             Spacer(1,12),
             Paragraph(f"<b>Name:</b> {student['full_name']} &nbsp;&nbsp; <b>Username:</b> {student['username']}", styles["Normal"]),
             Paragraph(f"<b>Email:</b> {student['email'] or '-'}", styles["Normal"]),
             Spacer(1,12),
             Paragraph(f"<b>Assessment average:</b> {summary['average']}% &nbsp;&nbsp; "
                       f"<b>Attendance:</b> {summary['attendance']}% &nbsp;&nbsp; "
                       f"<b>Quiz average:</b> {summary['quiz_average']}%", styles["Normal"]),
             Spacer(1,16)]
    data = [["Subject","Assessment","Date","Score"]]
    data += [[r["name"],r["title"],r["assessment_date"],f"{r['score']}/{r['max_score']}"] for r in marks]
    table = Table(data, repeatRows=1, colWidths=[110,150,90,90])
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#243B64")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#D5DCE8")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F2F5FA")]),
        ("PADDING",(0,0),(-1,-1),7)
    ]))
    story.append(table)
    doc.build(story)
