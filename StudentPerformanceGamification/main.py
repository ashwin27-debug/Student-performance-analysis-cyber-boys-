import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from database import init_db, connect, hash_password
from auth import login
from gamification import total_xp, level_for_xp, award_xp, student_badges, leaderboard
from analytics import student_summary, subject_performance, class_overview
from reports import export_students_csv, export_student_pdf

APP_BG = "#F3F6FB"
NAVY = "#1E3153"
BLUE = "#315EAA"
TEAL = "#168C83"
GOLD = "#E6A23C"
TEXT = "#26344A"

class StudentPerformanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Analysis Through Gamification")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 680)
        self.root.configure(bg=APP_BG)
        self.user = None
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configure_style()
        self.show_login()

    def configure_style(self):
        self.style.configure("TFrame", background=APP_BG)
        self.style.configure("TLabel", background=APP_BG, foreground=TEXT, font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground=NAVY)
        self.style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground="#65748B")
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.style.configure("Primary.TButton", background=BLUE, foreground="white")
        self.style.map("Primary.TButton", background=[("active","#244B8E")])
        self.style.configure("Treeview", font=("Segoe UI", 9), rowheight=28,
                             background="white", fieldbackground="white")
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                             background="#E7EDF6", foreground=NAVY)
        self.style.configure("TNotebook.Tab", padding=(15,9), font=("Segoe UI", 9, "bold"))

    def clear(self):
        for child in self.root.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear()
        outer = tk.Frame(self.root, bg=APP_BG)
        outer.pack(fill="both", expand=True)
        card = tk.Frame(outer, bg="white", padx=42, pady=38,
                        highlightbackground="#DCE4F0", highlightthickness=1)
        card.place(relx=.5, rely=.5, anchor="center")
        tk.Label(card, text="🎓", font=("Segoe UI Emoji", 34), bg="white").pack(pady=(0,8))
        tk.Label(card, text="STUDENT PERFORMANCE", font=("Segoe UI", 20, "bold"),
                 fg=NAVY, bg="white").pack()
        tk.Label(card, text="ANALYSIS THROUGH GAMIFICATION", font=("Segoe UI", 10, "bold"),
                 fg=TEAL, bg="white").pack(pady=(3,22))
        tk.Label(card, text="Sign in to continue", font=("Segoe UI", 10),
                 fg="#65748B", bg="white").pack(pady=(0,18))
        tk.Label(card, text="Username", bg="white", fg=TEXT).pack(anchor="w")
        username = ttk.Entry(card, width=38, font=("Segoe UI", 11))
        username.pack(pady=(5,13), ipady=5)
        tk.Label(card, text="Password", bg="white", fg=TEXT).pack(anchor="w")
        password = ttk.Entry(card, width=38, show="●", font=("Segoe UI", 11))
        password.pack(pady=(5,18), ipady=5)
        def do_login(event=None):
            account = login(username.get(), password.get())
            if not account:
                messagebox.showerror("Login failed", "Incorrect username or password.")
                return
            self.user = account
            self.show_dashboard()
        ttk.Button(card, text="SIGN IN", style="Primary.TButton",
                   command=do_login).pack(fill="x", ipady=4)
        tk.Label(card, text="Demo admin: admin / Admin@123\nDemo student: student1 / Student@123",
                 bg="white", fg="#7B8798", font=("Segoe UI", 9), justify="center").pack(pady=(18,0))
        username.focus_set()
        self.root.bind("<Return>", do_login)

    def show_dashboard(self):
        self.root.unbind("<Return>")
        self.clear()
        header = tk.Frame(self.root, bg=NAVY, height=74)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🎓  LEARN • PLAY • ACHIEVE",
                 bg=NAVY, fg="white", font=("Segoe UI", 17, "bold")).pack(side="left", padx=25)
        right = tk.Frame(header, bg=NAVY)
        right.pack(side="right", padx=22)
        tk.Label(right, text=f"{self.user['full_name']}  |  {self.user['role'].upper()}",
                 bg=NAVY, fg="#E6EDF8", font=("Segoe UI", 10, "bold")).pack(side="left", padx=12)
        ttk.Button(right, text="Logout", command=self.show_login).pack(side="left")
        body = ttk.Frame(self.root, padding=18)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=f"Welcome, {self.user['full_name']}!", style="Title.TLabel").pack(anchor="w")
        ttk.Label(body, text="Your learning progress, achievements and insights in one place.",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(2,14))
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(fill="both", expand=True)
        if self.user["role"] == "admin":
            self.add_admin_tabs()
        else:
            self.add_student_tabs()

    def add_tab(self, title):
        frame = ttk.Frame(self.tabs, padding=16)
        self.tabs.add(frame, text=title)
        return frame

    def make_tree(self, parent, columns, headings=None, height=12):
        wrap = ttk.Frame(parent)
        wrap.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=(headings or {}).get(col, col.replace("_"," ").title()))
            tree.column(col, width=130, anchor="center")
        sy = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.grid(row=0,column=0,sticky="nsew")
        sy.grid(row=0,column=1,sticky="ns")
        sx.grid(row=1,column=0,sticky="ew")
        wrap.rowconfigure(0,weight=1); wrap.columnconfigure(0,weight=1)
        return tree

    def metric_cards(self, parent, metrics):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=10)
        for title, value, color in metrics:
            card = tk.Frame(row, bg="white", padx=18, pady=14,
                            highlightbackground="#E0E7F0", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0,10))
            tk.Label(card, text=title.upper(), bg="white", fg="#75839A",
                     font=("Segoe UI",8,"bold")).pack(anchor="w")
            tk.Label(card, text=str(value), bg="white", fg=color,
                     font=("Segoe UI",22,"bold")).pack(anchor="w", pady=(5,0))

    def add_admin_tabs(self):
        self.admin_overview()
        self.admin_students()
        self.admin_subjects_marks()
        self.admin_attendance()
        self.admin_quizzes()
        self.admin_leaderboard()
        self.admin_reports()

    def admin_overview(self):
        f = self.add_tab("Overview")
        data = class_overview()
        self.metric_cards(f, [
            ("Students",data["students"],BLUE),
            ("Class average",f'{data["average"]}%',TEAL),
            ("Attendance",f'{data["attendance"]}%',GOLD),
            ("Quiz attempts",data["quiz_attempts"],NAVY)
        ])
        ttk.Label(f, text="Application overview", style="Title.TLabel").pack(anchor="w", pady=(18,5))
        ttk.Label(f, text="Use the tabs to manage student records, record assessments, track attendance, create learning activities and export reports.").pack(anchor="w")
        ttk.Label(f, text="Gamification: students earn 10 XP for each assessment record, 2 XP for each attendance record, and 10 XP per correct quiz answer.").pack(anchor="w", pady=10)
        ttk.Label(f, text="Subject-wise class performance", style="Title.TLabel").pack(anchor="w", pady=(16, 4))
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            rows = subject_performance()
            if rows:
                fig = Figure(figsize=(7.2, 2.5), dpi=100)
                ax = fig.add_subplot(111)
                ax.bar([r["name"] for r in rows],
                       [round(r["average"], 1) for r in rows],
                       color=["#315EAA", "#168C83", "#E6A23C", "#6B78B8"][:len(rows)])
                ax.set_ylim(0, 100)
                ax.set_ylabel("Average (%)")
                ax.set_title("Average assessment score by subject")
                ax.grid(axis="y", alpha=.2)
                fig.tight_layout()
                chart = FigureCanvasTkAgg(fig, master=f)
                chart.draw()
                chart.get_tk_widget().pack(fill="x", pady=4)
            else:
                ttk.Label(f, text="No assessment data available for charting yet.").pack(anchor="w")
        except ImportError:
            ttk.Label(f, text="Install matplotlib to display dashboard charts: pip install matplotlib").pack(anchor="w")
        ttk.Button(f, text="Refresh dashboard", command=self.refresh_dashboard).pack(anchor="w", pady=10)

    def refresh_dashboard(self):
        messagebox.showinfo("Dashboard", "Dashboard values refresh when you reopen the Overview tab or restart the app.")

    def admin_students(self):
        f = self.add_tab("Students")
        bar = ttk.Frame(f); bar.pack(fill="x")
        ttk.Label(bar, text="Student directory", style="Title.TLabel").pack(side="left")
        ttk.Button(bar, text="Add student", style="Primary.TButton",
                   command=self.add_student_dialog).pack(side="right")
        ttk.Button(bar, text="Delete selected", command=lambda:self.delete_selected_student(tree)).pack(side="right", padx=8)
        tree = self.make_tree(f, ("id","full_name","username","email","average","xp"),
                              {"id":"ID","full_name":"Student name","username":"Username",
                               "email":"Email","average":"Average %","xp":"XP"})
        self.load_students(tree)

    def load_students(self, tree):
        tree.delete(*tree.get_children())
        with connect() as con:
            rows = con.execute("""
                SELECT u.id,u.full_name,u.username,u.email,
                COALESCE((SELECT AVG(a.score*100.0/a.max_score) FROM assessments a WHERE a.student_id=u.id),0) avg,
                COALESCE((SELECT SUM(x.points) FROM xp_transactions x WHERE x.student_id=u.id),0) xp
                FROM users u WHERE role='student' ORDER BY full_name
            """).fetchall()
        for r in rows:
            tree.insert("", "end", values=(r["id"],r["full_name"],r["username"],r["email"] or "",
                                           f'{r["avg"]:.1f}',r["xp"]))

    def add_student_dialog(self):
        self.student_form()

    def student_form(self):
        win = tk.Toplevel(self.root); win.title("Add student"); win.geometry("390x360")
        win.configure(bg="white"); win.transient(self.root); win.grab_set()
        fields = {}
        for label in ("Full name","Username","Email","Password"):
            tk.Label(win,text=label,bg="white",fg=TEXT).pack(anchor="w",padx=24,pady=(12,2))
            ent = ttk.Entry(win,width=40,show="●" if label=="Password" else "")
            ent.pack(padx=24,ipady=4)
            fields[label] = ent
        def save():
            name=fields["Full name"].get().strip()
            username=fields["Username"].get().strip()
            email=fields["Email"].get().strip()
            password=fields["Password"].get()
            if not name or not username or len(password)<8:
                messagebox.showwarning("Validation","Name, username and a password of at least 8 characters are required.",parent=win); return
            try:
                with connect() as con:
                    con.execute("INSERT INTO users(username,password_hash,role,full_name,email) VALUES(?,?,?,?,?)",
                                (username,hash_password(password),"student",name,email))
                messagebox.showinfo("Success","Student account created.",parent=win); win.destroy()
                self.show_dashboard()
            except Exception as e:
                messagebox.showerror("Could not save",str(e),parent=win)
        ttk.Button(win,text="Create student",style="Primary.TButton",command=save).pack(fill="x",padx=24,pady=20)

    def delete_selected_student(self, tree):
        selected=tree.selection()
        if not selected: return
        vals=tree.item(selected[0],"values")
        if not messagebox.askyesno("Confirm",f"Delete student {vals[1]} and their records?"): return
        with connect() as con:
            con.execute("DELETE FROM users WHERE id=? AND role='student'",(vals[0],))
        self.show_dashboard()

    def get_subjects(self):
        with connect() as con:
            return con.execute("SELECT id,name,code FROM subjects ORDER BY name").fetchall()

    def get_students(self):
        with connect() as con:
            return con.execute("SELECT id,full_name FROM users WHERE role='student' ORDER BY full_name").fetchall()

    def admin_subjects_marks(self):
        f=self.add_tab("Subjects & Marks")
        top=ttk.Frame(f); top.pack(fill="x")
        ttk.Label(top,text="Record assessment",style="Title.TLabel").pack(side="left")
        ttk.Button(top,text="Add subject",command=self.add_subject_dialog).pack(side="right")
        students=self.get_students(); subjects=self.get_subjects()
        student_var=tk.StringVar(); subject_var=tk.StringVar()
        title_var=tk.StringVar(value="Unit Test"); score_var=tk.StringVar(); max_var=tk.StringVar(value="100")
        date_var=tk.StringVar(value=date.today().isoformat())
        form=ttk.Frame(f); form.pack(fill="x",pady=10)
        self.form_combo(form,"Student",student_var,[f'{s["id"]}|{s["full_name"]}' for s in students],0,0)
        self.form_combo(form,"Subject",subject_var,[f'{s["id"]}|{s["name"]}' for s in subjects],0,2)
        self.form_entry(form,"Assessment title",title_var,1,0)
        self.form_entry(form,"Score",score_var,1,2)
        self.form_entry(form,"Maximum score",max_var,2,0)
        self.form_entry(form,"Date (YYYY-MM-DD)",date_var,2,2)
        def save():
            try:
                sid=int(student_var.get().split("|")[0]); subid=int(subject_var.get().split("|")[0])
                score=float(score_var.get()); maximum=float(max_var.get())
                if maximum<=0 or score<0 or score>maximum: raise ValueError("Score must be between 0 and maximum score.")
                with connect() as con:
                    con.execute("""INSERT INTO assessments(student_id,subject_id,title,assessment_date,score,max_score)
                                   VALUES(?,?,?,?,?,?)""",(sid,subid,title_var.get().strip(),date_var.get(),score,maximum))
                award_xp(sid,10,"Assessment recorded")
                messagebox.showinfo("Saved","Assessment saved. Student awarded 10 XP.")
                self.show_dashboard()
            except Exception as e: messagebox.showerror("Invalid entry",str(e))
        ttk.Button(f,text="Save assessment (+10 XP)",style="Primary.TButton",command=save).pack(anchor="w")
        tree=self.make_tree(f,("student","subject","title","date","score","percentage"))
        with connect() as con:
            rows=con.execute("""SELECT u.full_name,s.name,a.title,a.assessment_date,a.score,a.max_score
                FROM assessments a JOIN users u ON u.id=a.student_id JOIN subjects s ON s.id=a.subject_id
                ORDER BY a.assessment_date DESC LIMIT 100""").fetchall()
        for r in rows:
            tree.insert("","end",values=(r["full_name"],r["name"],r["title"],r["assessment_date"],
                                         f'{r["score"]}/{r["max_score"]}',f'{r["score"]*100/r["max_score"]:.1f}%'))

    def form_combo(self,parent,label,var,values,row,col):
        box=ttk.Frame(parent); box.grid(row=row,column=col,sticky="ew",padx=5,pady=5)
        ttk.Label(box,text=label).pack(anchor="w")
        combo=ttk.Combobox(box,textvariable=var,values=values,state="readonly",width=31)
        combo.pack(fill="x",ipady=3)
        if values: combo.current(0)
    def form_entry(self,parent,label,var,row,col):
        box=ttk.Frame(parent); box.grid(row=row,column=col,sticky="ew",padx=5,pady=5)
        ttk.Label(box,text=label).pack(anchor="w")
        ttk.Entry(box,textvariable=var,width=34).pack(fill="x",ipady=3)

    def add_subject_dialog(self):
        win=tk.Toplevel(self.root); win.title("Add subject"); win.geometry("350x230"); win.grab_set()
        name=tk.StringVar(); code=tk.StringVar(); desc=tk.StringVar()
        for label,var in [("Subject name",name),("Subject code",code),("Description",desc)]:
            ttk.Label(win,text=label).pack(anchor="w",padx=18,pady=(10,0))
            ttk.Entry(win,textvariable=var).pack(fill="x",padx=18,ipady=3)
        def save():
            try:
                with connect() as con: con.execute("INSERT INTO subjects(name,code,description) VALUES(?,?,?)",(name.get(),code.get().upper(),desc.get()))
                win.destroy(); messagebox.showinfo("Saved","Subject added. Reopen the Marks tab to refresh.")
            except Exception as e: messagebox.showerror("Error",str(e),parent=win)
        ttk.Button(win,text="Save subject",command=save).pack(pady=16)

    def admin_attendance(self):
        f=self.add_tab("Attendance")
        ttk.Label(f,text="Record attendance",style="Title.TLabel").pack(anchor="w")
        students=self.get_students(); subjects=self.get_subjects()
        sv=tk.StringVar(); sub=tk.StringVar(); dt=tk.StringVar(value=date.today().isoformat()); status=tk.StringVar(value="Present")
        form=ttk.Frame(f); form.pack(fill="x",pady=12)
        self.form_combo(form,"Student",sv,[f'{s["id"]}|{s["full_name"]}' for s in students],0,0)
        self.form_combo(form,"Subject",sub,[f'{s["id"]}|{s["name"]}' for s in subjects],0,2)
        self.form_entry(form,"Date (YYYY-MM-DD)",dt,1,0)
        self.form_combo(form,"Status",status,["Present","Absent","Late"],1,2)
        def save():
            try:
                sid=int(sv.get().split("|")[0]); subid=int(sub.get().split("|")[0])
                with connect() as con:
                    con.execute("""INSERT INTO attendance(student_id,subject_id,attendance_date,status)
                                   VALUES(?,?,?,?) ON CONFLICT(student_id,subject_id,attendance_date)
                                   DO UPDATE SET status=excluded.status""",(sid,subid,dt.get(),status.get()))
                if status.get() in ("Present","Late"): award_xp(sid,2,"Attendance recorded")
                messagebox.showinfo("Saved","Attendance saved.")
                self.show_dashboard()
            except Exception as e: messagebox.showerror("Error",str(e))
        ttk.Button(f,text="Save attendance",style="Primary.TButton",command=save).pack(anchor="w")
        tree=self.make_tree(f,("student","subject","date","status"))
        with connect() as con:
            rows=con.execute("""SELECT u.full_name,s.name,a.attendance_date,a.status FROM attendance a
                JOIN users u ON u.id=a.student_id JOIN subjects s ON s.id=a.subject_id
                ORDER BY a.attendance_date DESC LIMIT 100""").fetchall()
        for r in rows: tree.insert("","end",values=tuple(r))

    def admin_quizzes(self):
        f=self.add_tab("Quizzes")
        ttk.Label(f,text="Quiz library",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="Students can take the sample Python Fundamentals quiz from their account.").pack(anchor="w",pady=5)
        tree=self.make_tree(f,("title","subject","questions","status"))
        with connect() as con:
            rows=con.execute("""SELECT q.title,COALESCE(s.name,'General'),COUNT(que.id),q.active
                FROM quizzes q LEFT JOIN subjects s ON s.id=q.subject_id
                LEFT JOIN questions que ON que.quiz_id=q.id GROUP BY q.id""").fetchall()
        for r in rows: tree.insert("","end",values=(r[0],r[1],r[2],"Active" if r[3] else "Inactive"))
        ttk.Label(f,text="To extend the quiz library, add quiz and question records to the quizzes and questions tables in the database.").pack(anchor="w",pady=8)

    def admin_leaderboard(self):
        f=self.add_tab("Leaderboard")
        ttk.Label(f,text="Learning leaderboard",style="Title.TLabel").pack(anchor="w")
        tree=self.make_tree(f,("rank","student","xp","level"))
        for idx,r in enumerate(leaderboard(100),1):
            tree.insert("","end",values=(idx,r["full_name"],r["xp"],level_for_xp(r["xp"])))

    def admin_reports(self):
        f=self.add_tab("Reports")
        ttk.Label(f,text="Export reports",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="Export class-wide student metrics to CSV or generate an individual PDF report.").pack(anchor="w",pady=6)
        ttk.Button(f,text="Export all students to CSV",style="Primary.TButton",
                   command=self.export_csv).pack(anchor="w",pady=8)
        students=self.get_students()
        var=tk.StringVar()
        self.form_combo(f,"Select student for PDF",var,[f'{s["id"]}|{s["full_name"]}' for s in students],0,0)
        ttk.Button(f,text="Export selected student PDF",command=lambda:self.export_pdf(var.get())).pack(anchor="w",pady=8)

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")])
        if path:
            try: export_students_csv(path); messagebox.showinfo("Export complete",f"Saved:\n{path}")
            except Exception as e: messagebox.showerror("Export error",str(e))

    def export_pdf(self,selection):
        if not selection: messagebox.showwarning("Select student","Choose a student first."); return
        path=filedialog.asksaveasfilename(defaultextension=".pdf",filetypes=[("PDF files","*.pdf")])
        if path:
            try: export_student_pdf(int(selection.split("|")[0]),path); messagebox.showinfo("Export complete",f"Saved:\n{path}")
            except Exception as e: messagebox.showerror("Export error",str(e))

    def add_student_tabs(self):
        self.student_overview()
        self.student_performance()
        self.student_quiz()
        self.student_leaderboard()

    def student_overview(self):
        f=self.add_tab("My Dashboard")
        self.refresh_student_overview(f)

    def refresh_student_overview(self,f):
        data=student_summary(self.user["id"])
        xp=total_xp(self.user["id"])
        level=level_for_xp(xp)
        self.metric_cards(f,[
            ("Assessment average",f'{data["average"]}%',BLUE),
            ("Attendance",f'{data["attendance"]}%',TEAL),
            ("Experience points",xp,GOLD),
            ("Current level",level,NAVY)
        ])
        ttk.Label(f,text="Your learning journey",style="Title.TLabel").pack(anchor="w",pady=(20,5))
        ttk.Label(f,text=f'You have completed {data["tests"]} assessments and {data["quiz_attempts"]} quizzes.').pack(anchor="w")
        ttk.Label(f,text=f'Quiz average: {data["quiz_average"]}%  |  Best assessment: {data["best"]}%').pack(anchor="w",pady=4)
        progress=(xp%100)/100
        ttk.Label(f,text=f"Progress to level {level+1}: {int(progress*100)}%").pack(anchor="w",pady=(12,2))
        pb=ttk.Progressbar(f,maximum=100,value=progress*100,length=450)
        pb.pack(anchor="w")
        ttk.Label(f,text="Your badges",style="Title.TLabel").pack(anchor="w",pady=(20,5))
        badges=student_badges(self.user["id"])
        if badges:
            ttk.Label(f,text="   ".join(f'{b["icon"]} {b["name"]}' for b in badges)).pack(anchor="w")
        else:
            ttk.Label(f,text="Complete learning activities to unlock your first badge.").pack(anchor="w")

    def student_performance(self):
        f=self.add_tab("My Performance")
        data=student_summary(self.user["id"])
        self.metric_cards(f,[("Average",f'{data["average"]}%',BLUE),("Attendance",f'{data["attendance"]}%',TEAL),
                             ("Quiz average",f'{data["quiz_average"]}%',GOLD)])
        ttk.Label(f,text="Subject-wise performance",style="Title.TLabel").pack(anchor="w",pady=(15,5))
        tree=self.make_tree(f,("subject","average"))
        subject_rows = subject_performance(self.user["id"])
        for r in subject_rows:
            tree.insert("","end",values=(r["name"],f'{r["average"]:.1f}%'))
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            if subject_rows:
                fig = Figure(figsize=(7.2, 2.8), dpi=100)
                ax = fig.add_subplot(111)
                ax.bar([r["name"] for r in subject_rows],
                       [round(r["average"], 1) for r in subject_rows],
                       color="#315EAA")
                ax.set_ylim(0, 100)
                ax.set_ylabel("Average (%)")
                ax.set_title("Your subject-wise performance")
                ax.grid(axis="y", alpha=.2)
                fig.tight_layout()
                chart = FigureCanvasTkAgg(fig, master=f)
                chart.draw()
                chart.get_tk_widget().pack(fill="x", pady=8)
        except ImportError:
            ttk.Label(f,text="Install matplotlib to display performance charts.").pack(anchor="w")
        ttk.Label(f,text="Performance is calculated from the average percentage of recorded assessments.").pack(anchor="w",pady=8)

    def student_quiz(self):
        f=self.add_tab("Take a Quiz")
        ttk.Label(f,text="Available quizzes",style="Title.TLabel").pack(anchor="w")
        with connect() as con:
            quizzes=con.execute("""SELECT q.id,q.title,q.description,COUNT(que.id) count
                FROM quizzes q LEFT JOIN questions que ON que.quiz_id=q.id
                WHERE q.active=1 GROUP BY q.id""").fetchall()
        if not quizzes:
            ttk.Label(f,text="No active quizzes are available yet.").pack(anchor="w",pady=10)
        for quiz in quizzes:
            card=tk.Frame(f,bg="white",padx=16,pady=13,highlightbackground="#DFE6F0",highlightthickness=1)
            card.pack(fill="x",pady=7)
            tk.Label(card,text=quiz["title"],bg="white",fg=NAVY,font=("Segoe UI",12,"bold")).pack(anchor="w")
            tk.Label(card,text=f'{quiz["description"]}  •  {quiz["count"]} questions',
                     bg="white",fg="#718096").pack(anchor="w",pady=4)
            ttk.Button(card,text="Start quiz",style="Primary.TButton",
                       command=lambda qid=quiz["id"]:self.take_quiz(qid)).pack(anchor="e")

    def take_quiz(self,quiz_id):
        with connect() as con:
            questions=con.execute("SELECT * FROM questions WHERE quiz_id=?",(quiz_id,)).fetchall()
        if not questions:
            messagebox.showinfo("Quiz","This quiz has no questions."); return
        win=tk.Toplevel(self.root); win.title("Quiz challenge"); win.geometry("680x570")
        win.configure(bg="white"); win.transient(self.root); win.grab_set()
        answers=[]
        canvas=tk.Canvas(win,bg="white",highlightthickness=0)
        canvas.pack(fill="both",expand=True,padx=20,pady=15)
        ttk.Label(win,text=f"Quiz challenge • {len(questions)} questions").pack()
        for idx,q in enumerate(questions,1):
            group=tk.LabelFrame(canvas,text=f"Question {idx}",bg="white",fg=NAVY,padx=10,pady=8)
            group.pack(fill="x",pady=6)
            tk.Label(group,text=q["question"],bg="white",fg=TEXT,wraplength=580,justify="left").pack(anchor="w")
            var=tk.StringVar(value="")
            for key in ("A","B","C","D"):
                tk.Radiobutton(group,text=f'{key}. {q["option_"+key.lower()]}',variable=var,value=key,
                               bg="white",activebackground="white",anchor="w").pack(fill="x")
            answers.append((q,var))
        def submit():
            if any(not var.get() for _,var in answers):
                messagebox.showwarning("Incomplete","Please answer every question.",parent=win); return
            correct=sum(1 for q,var in answers if q["correct_option"]==var.get())
            total=len(questions); points=correct*10
            with connect() as con:
                con.execute("INSERT INTO quiz_attempts(student_id,quiz_id,score,total) VALUES(?,?,?,?)",
                            (self.user["id"],quiz_id,correct,total))
            if points: award_xp(self.user["id"],points,f"Quiz completed: {correct}/{total} correct")
            messagebox.showinfo("Quiz result",f"You scored {correct}/{total}.\nYou earned {points} XP!")
            win.destroy()
            self.show_dashboard()
        ttk.Button(win,text="Submit answers",style="Primary.TButton",command=submit).pack(pady=12)

    def student_leaderboard(self):
        f=self.add_tab("Leaderboard")
        ttk.Label(f,text="Leaderboard",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="Earn XP by completing quizzes and learning activities.").pack(anchor="w",pady=4)
        tree=self.make_tree(f,("rank","student","xp","level"))
        for idx,r in enumerate(leaderboard(100),1):
            tree.insert("","end",values=(idx,r["full_name"],r["xp"],level_for_xp(r["xp"])))

def main():
    init_db()
    root=tk.Tk()
    StudentPerformanceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
