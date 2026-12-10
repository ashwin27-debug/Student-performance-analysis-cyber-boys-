from database import connect

def total_xp(student_id):
    with connect() as con:
        return int(con.execute(
            "SELECT COALESCE(SUM(points),0) FROM xp_transactions WHERE student_id=?",
            (student_id,)).fetchone()[0])

def level_for_xp(xp):
    # Every 100 XP advances one level.
    return max(1, xp // 100 + 1)

def award_xp(student_id, points, reason):
    if points <= 0:
        return
    with connect() as con:
        con.execute("INSERT INTO xp_transactions(student_id,points,reason) VALUES(?,?,?)",
                    (student_id, points, reason))
    award_eligible_badges(student_id)

def award_eligible_badges(student_id):
    xp = total_xp(student_id)
    with connect() as con:
        badges = con.execute("SELECT * FROM badges WHERE xp_required<=?", (xp,)).fetchall()
        for badge in badges:
            con.execute("""INSERT OR IGNORE INTO student_badges(student_id,badge_id)
                           VALUES(?,?)""", (student_id, badge["id"]))

def student_badges(student_id):
    with connect() as con:
        return con.execute("""SELECT b.name,b.description,b.icon,sb.earned_at
            FROM student_badges sb JOIN badges b ON b.id=sb.badge_id
            WHERE sb.student_id=? ORDER BY sb.earned_at DESC""", (student_id,)).fetchall()

def leaderboard(limit=20):
    with connect() as con:
        return con.execute("""
            SELECT u.id,u.full_name,COALESCE(SUM(x.points),0) AS xp
            FROM users u LEFT JOIN xp_transactions x ON x.student_id=u.id
            WHERE u.role='student'
            GROUP BY u.id ORDER BY xp DESC,u.full_name LIMIT ?
        """, (limit,)).fetchall()
