from flask import Flask, request, session, redirect, send_from_directory
import sqlite3, re, os

app = Flask(__name__)
app.secret_key = "laec_secret_key_2026"

ADMIN_USER = "Laec"
ADMIN_PASS = "Laec@123"
BRANCHES = {"CS": "CSE", "AI": "AIML", "EC": "ECE", "ME": "Mechanical Engineering", "EE": "EEE", "CV": "Civil Engineering"}

def db():
    con = sqlite3.connect("database.db")
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, usn TEXT UNIQUE, branch TEXT, password TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS suggestions (id INTEGER PRIMARY KEY AUTOINCREMENT, usn TEXT, name TEXT, branch TEXT, category TEXT, title TEXT, message TEXT, status TEXT DEFAULT 'Pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    con.commit(); con.close()

init_db()

@app.route("/banner.jpg")
def banner():
    return send_from_directory(".", "Laec.png")

def page(title, body):
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - LAEC</title>
<style>
*{{box-sizing:border-box;font-family:Arial,sans-serif}}
body{{margin:0;min-height:100vh;background:#eef4fb;position:relative}}
body::before{{content:"";position:fixed;inset:0;background:url('/banner.jpg') center/cover no-repeat;opacity:.16;z-index:-1}}
header{{text-align:center;padding:28px 15px 10px}}
header img{{max-width:520px;width:92%;border-radius:14px;box-shadow:0 4px 18px #0003}}
h1{{color:#0b3d91;margin:14px 0 4px;font-size:30px}}
h2{{color:#1565c0;margin:0 0 18px;font-size:21px}}
.card{{max-width:560px;margin:0 auto 35px;background:#ffffffee;padding:26px;border-radius:16px;box-shadow:0 6px 24px #0002}}
input,select,textarea{{width:100%;padding:12px;margin:7px 0 14px;border:1px solid #b9c9dd;border-radius:9px;font-size:15px}}
button,.btn{{display:block;width:100%;padding:13px;background:#0b5ed7;color:#fff;border:0;border-radius:9px;font-size:16px;font-weight:bold;text-align:center;text-decoration:none;cursor:pointer}}
.btn2{{background:#fff;color:#0b5ed7;border:2px solid #0b5ed7;margin-top:10px}}
.err{{background:#ffe3e3;color:#a00;padding:11px;border-radius:9px;margin-bottom:12px}}
.ok{{background:#e2f6e5;color:#176b2a;padding:11px;border-radius:9px;margin-bottom:12px}}
.stat{{background:#e8f1ff;padding:18px;border-radius:12px;text-align:center;font-size:18px;margin-bottom:16px}}
.stat b{{font-size:34px;color:#0b3d91;display:block}}
.item{{background:#f4f8ff;border-left:5px solid #0b5ed7;padding:14px;border-radius:10px;margin:12px 0}}
small{{color:#555}}
</style></head><body>
<header><img src="/banner.jpg" alt="College Banner">
<h1>Lingaraj Appa Engineering College, Bidar</h1>
<h2>Digital Suggestion Box</h2></header>
<div class="card">{body}</div></body></html>"""

@app.route("/")
def home():
    if session.get("admin"): return redirect("/admin")
    if session.get("usn"): return redirect("/student")
    return page("Home", """<a class="btn" href="/student-login">Student Login</a>
<a class="btn btn2" href="/register">Student Register</a>
<a class="btn btn2" href="/admin-login">Admin Login</a>""")

@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        name = request.form["name"].strip()
        usn = request.form["usn"].strip().upper()
        password = request.form["password"]
        m = re.match(r"^3LA(23|24|25|26)(CS|AI|EC|ME|EE|CV)(\\d{{3}})$", usn)
        if not m:
            msg = '<div class="err">Invalid USN. Example: 3LA25AI001, 3LA25CS001, 3LA24CS001</div>'
        else:
            branch = BRANCHES[m.group(2)]
            try:
                con = db(); con.execute("INSERT INTO students(name,usn,branch,password) VALUES(?,?,?,?)", (name, usn, branch, password)); con.commit(); con.close()
                return redirect("/student-login")
            except:
                msg = '<div class="err">This USN is already registered. Please login.</div>'
    return page("Register", msg + """<h3>Student Register</h3>
<form method="post"><label>Full Name</label><input name="name" required>
<label>USN</label><input name="usn" placeholder="3LA25AI001" required>
<label>Password</label><input type="password" name="password" required>
<button>Register</button></form><a class="btn btn2" href="/">Back</a>""")

@app.route("/student-login", methods=["GET", "POST"])
def student_login():
    msg = ""
    if request.method == "POST":
        usn = request.form["usn"].strip().upper()
        con = db(); s = con.execute("SELECT * FROM students WHERE usn=? AND password=?", (usn, request.form["password"])).fetchone(); con.close()
        if s:
            session.clear(); session["usn"] = s["usn"]; session["name"] = s["name"]; session["branch"] = s["branch"]
            return redirect("/student")
        msg = '<div class="err">Invalid USN or password.</div>'
    return page("Student Login", msg + """<h3>Student Login</h3>
<form method="post"><label>USN</label><input name="usn" placeholder="3LA25AI001" required>
<label>Password</label><input type="password" name="password" required>
<button>Login</button></form>
<a class="btn btn2" href="/forgot-password">Forgot Password</a>
<a class="btn btn2" href="/register">New Student? Register</a>""")

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot():
    msg = ""
    if request.method == "POST":
        usn = request.form["usn"].strip().upper()
        con = db(); cur = con.execute("UPDATE students SET password=? WHERE usn=?", (request.form["password"], usn)); con.commit(); con.close()
        msg = '<div class="ok">Password updated. Please login.</div>' if cur.rowcount else '<div class="err">USN not found.</div>'
    return page("Forgot Password", msg + """<h3>Forgot Password</h3>
<form method="post"><label>USN</label><input name="usn" required>
<label>New Password</label><input type="password" name="password" required>
<button>Reset Password</button></form><a class="btn btn2" href="/student-login">Back to Login</a>""")

@app.route("/student", methods=["GET", "POST"])
def student():
    if not session.get("usn"): return redirect("/student-login")
    msg = ""
    if request.method == "POST":
        con = db(); con.execute("INSERT INTO suggestions(usn,name,branch,category,title,message) VALUES(?,?,?,?,?,?)",
            (session["usn"], session["name"], session["branch"], request.form["category"], request.form["title"], request.form["message"]))
        con.commit(); con.close(); msg = '<div class="ok">Suggestion submitted successfully.</div>'
    con = db(); rows = con.execute("SELECT * FROM suggestions WHERE usn=? ORDER BY id DESC", (session["usn"],)).fetchall(); con.close()
    items = "".join(f'<div class="item"><b>{r["title"]}</b> ({r["status"]})<br>{r["message"]}<br><small>{r["category"]} | {r["created_at"]}</small></div>' for r in rows)
    return page("Student", msg + f"""<h3>Welcome, {session['name']}</h3>
<p><b>USN:</b> {session['usn']} &nbsp; <b>Branch:</b> {session['branch']}</p>
<form method="post"><label>Category</label>
<select name="category"><option>Academic</option><option>Infrastructure</option><option>Library</option><option>Hostel</option><option>Canteen</option><option>Transport</option><option>Other</option></select>
<label>Title</label><input name="title" required>
<label>Your Suggestion</label><textarea name="message" rows="5" required></textarea>
<button>Submit Suggestion</button></form>
<h3>My Suggestions</h3>{items or '<p>No suggestions yet.</p>'}
<a class="btn btn2" href="/logout">Logout</a>""")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    msg = ""
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session.clear(); session["admin"] = True; return redirect("/admin")
        msg = '<div class="err">Invalid admin username or password.</div>'
    return page("Admin Login", msg + """<h3>Admin Login</h3>
<form method="post"><label>Username</label><input name="username" required>
<label>Password</label><input type="password" name="password" required>
<button>Login</button></form><a class="btn btn2" href="/">Back</a>""")

@app.route("/admin")
def admin():
    if not session.get("admin"): return redirect("/admin-login")
    con = db()
    total_students = con.execute("SELECT COUNT(*) c FROM students").fetchone()["c"]
    total_suggestions = con.execute("SELECT COUNT(*) c FROM suggestions").fetchone()["c"]
    rows = con.execute("SELECT * FROM suggestions ORDER BY id DESC").fetchall(); con.close()
    items = "".join(f'<div class="item"><b>{r["title"]}</b> ({r["status"]})<br>{r["message"]}<br><small>{r["name"]} | {r["usn"]} | {r["branch"]} | {r["category"]} | {r["created_at"]}</small><br><a href="/admin/status/{r["id"]}/Reviewed">Mark Reviewed</a> | <a href="/admin/status/{r["id"]}/Resolved">Mark Resolved</a></div>' for r in rows)
    return page("Admin", f"""<h3>Admin Dashboard</h3>
<div class="stat">Registered Students<b>{total_students}</b></div>
<div class="stat">Total Suggestions<b>{total_suggestions}</b></div>
<h3>All Suggestions</h3>{items or '<p>No suggestions yet.</p>'}
<a class="btn btn2" href="/logout">Logout</a>""")

@app.route("/admin/status/<int:sid>/<status>")
def status(sid, status):
    if not session.get("admin"): return redirect("/admin-login")
    con = db(); con.execute("UPDATE suggestions SET status=? WHERE id=?", (status, sid)); con.commit(); con.close()
    return redirect("/admin")

@app.route("/logout")
def logout():
    session.clear(); return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
