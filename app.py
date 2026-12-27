from flask import Flask, request, redirect, session, send_from_directory
import sqlite3, datetime, re
from markupsafe import escape

app = Flask(__name__)
app.secret_key = "LAEC-DIGITAL-SUGGESTION-BOX-2026"
app.permanent_session_lifetime = datetime.timedelta(days=30)
DB = "suggestion.db"
COLLEGE = "Lingaraj Appa Engineering College, Bidar"
BRANCHES = {"CS":"CSE","AI":"AIML","EC":"ECE","ME":"Mechanical Engineering","EE":"EEE","CV":"Civil Engineering"}

@app.route("/banner.jpg")
def banner():
    return send_from_directory(".", "banner.jpg")

def get_db():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, usn TEXT UNIQUE, password TEXT, branch TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS suggestions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usn TEXT, name TEXT, title TEXT, category TEXT, description TEXT,
        status TEXT DEFAULT 'Pending', reply TEXT DEFAULT '', created_at TEXT)""")
    db.commit(); db.close()

init_db()

def valid_usn(usn):
    return bool(re.match(r"^3LA\d{2}(CS|AI|EC|ME|EE|CV)\d{3}$", usn))

def stats():
    db = get_db()
    s = {
        "students": db.execute("SELECT COUNT(*) c FROM users").fetchone()["c"],
        "total": db.execute("SELECT COUNT(*) c FROM suggestions").fetchone()["c"],
        "pending": db.execute("SELECT COUNT(*) c FROM suggestions WHERE status='Pending'").fetchone()["c"],
        "solved": db.execute("SELECT COUNT(*) c FROM suggestions WHERE status='Solved'").fetchone()["c"],
    }
    db.close(); return s

CSS = """
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}
body{background:#eef2f7;color:#1e293b}
header{background:linear-gradient(135deg,#dbeafe,#eff6ff);color:#0f2a6b;text-align:center;padding:16px}
.banner{width:100%;max-width:1050px;height:auto;border-radius:14px;background:#fff;box-shadow:0 8px 25px rgba(15,42,107,.15)}
header h1{font-size:30px;margin:16px 0 6px}
header p{color:#334155;margin-top:6px}
.wrap{max-width:1050px;margin:24px auto;padding:0 14px 30px}
.card{background:#fff;border-radius:18px;padding:24px;margin-bottom:18px;box-shadow:0 10px 30px rgba(15,42,107,.10)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin-bottom:18px}
.stat{background:#fff;border-radius:16px;padding:20px;text-align:center;box-shadow:0 10px 30px rgba(15,42,107,.10)}
.stat b{font-size:32px;color:#0f2a6b;display:block}.stat span{color:#64748b;font-size:14px}
label{font-weight:600;font-size:14px;display:block;margin-top:12px}
input,select,textarea{width:100%;padding:13px;margin-top:6px;border:1px solid #cbd5e1;border-radius:11px;font-size:15px}
button,.btn{background:#0f2a6b;color:#fff;border:0;padding:13px 20px;border-radius:11px;cursor:pointer;
font-weight:700;width:100%;margin-top:16px;font-size:15px;display:inline-block;text-align:center;text-decoration:none}
.green{background:#16a34a}.red{background:#dc2626;width:auto;margin:0}.grey{background:#475569}
.note{background:#eff6ff;border-left:4px solid #2563eb;padding:12px;border-radius:9px;margin-top:14px;line-height:1.6;font-size:14px}
.error{background:#fef2f2;border-left:4px solid #dc2626;color:#991b1b;padding:12px;border-radius:9px;margin-top:14px;font-weight:600}
.success{background:#f0fdf4;border-left:4px solid #16a34a;color:#166534;padding:12px;border-radius:9px;margin-top:14px;font-weight:600}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.sug{border:1px solid #e2e8f0;border-radius:15px;padding:18px;margin-top:14px}
.meta{color:#64748b;font-size:14px;margin:7px 0}
.badge{padding:6px 12px;border-radius:20px;color:#fff;font-size:12px;font-weight:700}
.Pending{background:#f59e0b}.Solved{background:#16a34a}
.reply{background:#f0fdf4;border-left:4px solid #16a34a;padding:13px;border-radius:9px;margin-top:12px;line-height:1.6}
.empty{text-align:center;color:#64748b;padding:24px}
footer{text-align:center;color:#64748b;padding:20px;font-size:14px}
.tabs{display:flex;gap:10px;margin-bottom:18px}.tabs a{flex:1}
.tabs .btn{background:#e0eaff;color:#0f2a6b;margin:0}.tabs .btn.active{background:#0f2a6b;color:#fff}
"""

def page(body):
    s = stats()
    registered = ""
    if session.get("role") == "admin":
        registered = f"<div class='stat'><b>{s['students']}</b><span>Registered Students</span></div>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Digital Suggestion Box | {COLLEGE}</title><style>{CSS}</style></head><body>
<header>
<img class="banner" src="/banner.jpg" alt="{COLLEGE}">
<h1>Digital Suggestion Box</h1>
<p>Your Voice Matters. Share Your Suggestions for a Better Campus.</p></header>
<div class="wrap">
<div class="stats">{registered}
<div class="stat"><b>{s['total']}</b><span>Total Suggestions</span></div>
<div class="stat"><b>{s['pending']}</b><span>Pending</span></div>
<div class="stat"><b>{s['solved']}</b><span>Solved</span></div>
</div>{body}</div>
<footer>Digital Suggestion Box &copy; {COLLEGE}</footer></body></html>"""

def sug_card(s, admin=False):
    reply = f"<div class='reply'><b>Admin Reply:</b><br>{escape(s['reply'])}</div>" if s["reply"] else ""
    admin_box = ""
    if admin:
        if s["status"] == "Pending":
            btn = f"<button class='green' formaction='/solve/{s['id']}'>Mark as Solved with Reply</button>"
        else:
            btn = (f"<button class='grey' formaction='/unsolve/{s['id']}'>Reopen / Mark as Unsolved</button>"
                   f"<button class='green' formaction='/solve/{s['id']}'>Update Admin Reply</button>")
        admin_box = f"""<form method="post"><label>Admin Reply</label>
        <textarea name="reply" rows="3" placeholder="Explain how this suggestion was solved and what action was taken...">{escape(s['reply'])}</textarea>{btn}</form>"""
    return f"""<article class="sug"><div class="top"><h4>{escape(s['title'])}</h4>
    <span class="badge {s['status']}">{s['status']}</span></div>
    <p class="meta"><b>Category:</b> {escape(s['category'])} | <b>Submitted by:</b> {escape(s['name'])}</p>
    <p>{escape(s['description'])}</p><p class="meta">{escape(s['created_at'])}</p>{reply}{admin_box}</article>"""

@app.route("/")
def home():
    if session.get("role") == "admin":
        return redirect("/admin")
    if session.get("role") == "student":
        return redirect("/student")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        usn = request.form.get("usn", "").strip().upper()
        password = request.form.get("password", "").strip()
        if not valid_usn(usn):
            error = "Invalid USN. Only LAEC students are allowed. Example: 3LA25AI001"
        elif not password:
            error = "Please enter your password."
        else:
            db = get_db()
            user = db.execute("SELECT * FROM users WHERE usn=?", (usn,)).fetchone()
            if user:
                if user["password"] != password:
                    error = "Incorrect password. Please try again or contact the Admin."
                else:
                    session.permanent = True
                    session["role"] = "student"; session["usn"] = usn
                    db.close(); return redirect("/student")
            elif not name:
                error = "First-time registration: Please enter your full name."
            else:
                db.execute("INSERT INTO users(name,usn,password,branch) VALUES(?,?,?,?)",
                           (name, usn, password, BRANCHES[usn[5:7]]))
                db.commit()
                session.permanent = True
                session["role"] = "student"; session["usn"] = usn
                db.close(); return redirect("/student")
            db.close()
    err = f"<div class='error'>{escape(error)}</div>" if error else ""
    return page(f"""
    <section class="card">
    <div class="tabs"><a class="btn active" href="/login">Student Login</a>
    <a class="btn" href="/admin-login">Admin Login</a></div>
    <h3>Student Login / Registration</h3>{err}
    <form method="post">
    <label>Full Name <small>(Required only for first-time registration)</small></label>
    <input name="name" placeholder="Enter your full name">
    <label>University Seat Number (USN)</label>
    <input name="usn" placeholder="Example: 3LA25AI001" style="text-transform:uppercase" required>
    <label>Password</label>
    <input name="password" type="password" placeholder="Enter your password" required>
    <button>Register / Login</button></form>
    <div class="note"><b>First time?</b> Enter your Name, USN and Password to register.<br>
    <b>Already registered?</b> Enter only your USN and Password to log in directly.<br>
    Only students of {COLLEGE} can access this portal.</div>
    </section>""")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    error = ""
    if request.method == "POST":
        if request.form.get("username") == "Laec" and request.form.get("password") == "Laec@123":
            session.permanent = True; session["role"] = "admin"
            return redirect("/admin")
        error = "Invalid admin username or password."
    err = f"<div class='error'>{escape(error)}</div>" if error else ""
    return page(f"""
    <section class="card">
    <div class="tabs"><a class="btn" href="/login">Student Login</a>
    <a class="btn active" href="/admin-login">Admin Login</a></div>
    <h3>Administrator Login</h3>{err}
    <form method="post"><label>Admin Username</label>
    <input name="username" placeholder="Enter admin username" required>
    <label>Admin Password</label>
    <input name="password" type="password" placeholder="Enter admin password" required>
    <button>Login as Admin</button></form></section>""")

@app.route("/student", methods=["GET", "POST"])
def student():
    if session.get("role") != "student":
        return redirect("/login")
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE usn=?", (session["usn"],)).fetchone()
    message = ""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "Other")
        description = request.form.get("description", "").strip()
        anonymous = request.form.get("anonymous")
        if title and description:
            shown_name = "Anonymous Student" if anonymous else f"{user['name']} ({user['branch']})"
            db.execute("""INSERT INTO suggestions(usn,name,title,category,description,created_at)
                          VALUES(?,?,?,?,?,?)""",
                       (user["usn"], shown_name, title, category, description,
                        datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")))
            db.commit()
            message = "<div class='success'>Your suggestion has been submitted successfully.</div>"
        else:
            message = "<div class='error'>Please enter the suggestion title and details.</div>"
    mine = db.execute("SELECT * FROM suggestions WHERE usn=? ORDER BY id DESC",
                      (session["usn"],)).fetchall()
    db.close()
    cards = "".join(sug_card(s) for s in mine) or "<p class='empty'>You have not submitted any suggestion yet.</p>"
    return page(f"""
    <section class="card"><div class="top"><h3>Welcome, {escape(user['name'])}</h3>
    <a class="btn red" href="/logout">Logout</a></div>{message}
    <h3 style="margin-top:22px">Submit Your Suggestion</h3>
    <form method="post"><label>Suggestion Title</label>
    <input name="title" placeholder="Enter a short title for your suggestion" required>
    <label>Category</label><select name="category">
    <option>Academics</option><option>Classroom</option><option>Laboratory</option>
    <option>Library</option><option>Hostel</option><option>Canteen</option>
    <option>Transport</option><option>Campus Cleanliness</option>
    <option>Sports</option><option>Other</option></select>
    <label>Detailed Suggestion</label>
    <textarea name="description" rows="5" placeholder="Describe your suggestion clearly..." required></textarea>
    <label><input type="checkbox" name="anonymous" style="width:auto"> Submit Anonymously</label>
    <button class="green">Submit Suggestion</button></form></section>
    <section class="card"><h3>My Suggestions</h3>{cards}</section>""")

@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return redirect("/admin-login")
    db = get_db()
    all_sugs = db.execute("SELECT * FROM suggestions ORDER BY id DESC").fetchall()
    db.close()
    cards = "".join(sug_card(s, True) for s in all_sugs) or "<p class='empty'>No suggestions have been submitted yet.</p>"
    return page(f"""
    <section class="card"><div class="top"><h3>Admin Dashboard</h3>
    <a class="btn red" href="/logout">Logout</a></div>
    <div class="note">Total Registered Students: <b>{stats()['students']}</b><br>
    For student privacy, only the total number of registered students is displayed.</div></section>
    <section class="card"><h3>All Student Suggestions</h3>{cards}</section>""")

@app.route("/solve/<int:sid>", methods=["POST"])
def solve(sid):
    if session.get("role") != "admin":
        return redirect("/admin-login")
    reply = request.form.get("reply", "").strip()
    if reply:
        db = get_db()
        db.execute("UPDATE suggestions SET status='Solved', reply=? WHERE id=?", (reply, sid))
        db.commit(); db.close()
    return redirect("/admin")

@app.route("/unsolve/<int:sid>", methods=["POST"])
def unsolve(sid):
    if session.get("role") != "admin":
        return redirect("/admin-login")
    db = get_db()
    db.execute("UPDATE suggestions SET status='Pending' WHERE id=?", (sid,))
    db.commit(); db.close()
    return redirect("/admin")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
