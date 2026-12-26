from flask import Flask, request, redirect, session
import sqlite3, datetime, random, string
from markupsafe import escape

app = Flask(__name__)
app.secret_key = "SDC-DIGITAL-BOX-2026-PRO"
app.permanent_session_lifetime = datetime.timedelta(days=30)
DB = "suggestion.db"

def get_db():
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row; return db

def init_db():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, username TEXT UNIQUE, password TEXT, role TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS suggestions (id INTEGER PRIMARY KEY, code TEXT, category TEXT, text TEXT, status TEXT, time TEXT, solved_by TEXT)")
    db.execute("INSERT OR IGNORE INTO users (name,username,password,role) VALUES (?,?,?,?)", ("HOD", "hod", "hod123", "hod"))
    db.commit(); db.close()
init_db()

CSS = """
*{box-sizing:border-box;font-family:'Segoe UI',Inter,Arial,sans-serif}
body{margin:0;min-height:100vh;background:#eef4fb;color:#0f2b46}
nav{position:sticky;top:0;z-index:9;background:rgba(8,38,71,.96);color:#fff;padding:16px 30px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;box-shadow:0 8px 28px #08264744}
.logo{font-size:26px;font-weight:900}.logo span{color:#38bdf8}
.navtag{color:#bae6fd;font-size:14px;font-weight:700}
.wrap{max-width:1180px;margin:auto;padding:26px 20px}
.split{display:grid;grid-template-columns:1.15fr .85fr;gap:24px;align-items:stretch;margin-top:14px}
@media(max-width:820px){.split{grid-template-columns:1fr}.hero h1{font-size:38px!important}}
.hero{border-radius:26px;padding:46px 40px;color:#fff;background:radial-gradient(circle at 88% 12%,#38bdf866,transparent 38%),radial-gradient(circle at 8% 95%,#22c55e55,transparent 42%),linear-gradient(145deg,#082647,#0f5aa6 62%,#0284c7);box-shadow:0 22px 45px #08264744;display:flex;flex-direction:column;justify-content:center}
.hero .pill{display:inline-block;background:#ffffff22;border:1px solid #ffffff55;padding:7px 15px;border-radius:20px;font-weight:800;font-size:13px;letter-spacing:1px}
.hero h1{font-size:52px;line-height:1.1;margin:18px 0 10px}
.hero h3{margin:0 0 12px;color:#7dd3fc;font-size:22px;letter-spacing:1px}
.hero p{font-size:18px;color:#dbeafe;line-height:1.6}
.feat{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin-top:24px}
.feat div{background:#ffffff1c;border:1px solid #ffffff33;border-radius:16px;padding:16px}
.feat b{display:block;font-size:17px;margin-bottom:4px}.feat small{color:#dbeafe}
.card{background:#fff;padding:30px;border-radius:24px;box-shadow:0 18px 40px #08264722;border:1px solid #dbeafe}
.card h2{margin:14px 0 8px;font-size:29px}.sub{color:#5b7a94;margin:0 0 16px}
input,select,textarea,button{width:100%;padding:15px;margin:7px 0;border-radius:12px;border:1.5px solid #bcd7f5;font-size:16px;background:#f8fbff;outline:none}
input:focus,select:focus,textarea:focus{border-color:#0284c7;box-shadow:0 0 0 4px #0284c722;background:#fff}
button{background:linear-gradient(135deg,#0f5aa6,#0284c7);color:#fff;border:0;font-weight:900;cursor:pointer;box-shadow:0 10px 22px #0284c744}
.green{background:linear-gradient(135deg,#16a34a,#22c55e);box-shadow:0 10px 22px #16a34a44}
.tabs{display:flex;gap:8px;background:#e8f1fb;padding:6px;border-radius:15px}
.tabs a{flex:1;text-align:center;padding:13px 4px;border-radius:11px;color:#46617c;text-decoration:none;font-weight:900}
.tabs a.on{background:#fff;color:#0f5aa6;box-shadow:0 5px 14px #08264722}
.error{background:#fee2e2;color:#991b1b;padding:14px;border-radius:12px;font-weight:700;margin:10px 0}
.notice{background:#dcfce7;color:#14532d;border:1px solid #86efac;padding:15px;border-radius:13px;font-weight:700}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:17px;margin:18px 0}
.stat{border-radius:20px;padding:24px;color:#fff;box-shadow:0 16px 32px #08264733}
.stat small{font-weight:800;letter-spacing:1px;opacity:.9}.stat div{font-size:42px;font-weight:900;margin-top:5px}
.s1{background:linear-gradient(145deg,#0f5aa6,#0284c7)}.s2{background:linear-gradient(145deg,#d97706,#f59e0b)}
.s3{background:linear-gradient(145deg,#16a34a,#22c55e)}.s4{background:linear-gradient(145deg,#6d28d9,#8b5cf6)}
.panel{background:#fff;border-radius:22px;padding:27px;margin:18px 0;box-shadow:0 14px 34px #0826471c;border:1px solid #dbeafe}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
.avatar{width:60px;height:60px;border-radius:50%;background:linear-gradient(145deg,#0f5aa6,#38bdf8);color:#fff;display:flex;align-items:center;justify-content:center;font-size:27px;font-weight:900}
.rolebadge{background:#e0f2fe;color:#075985;padding:5px 13px;border-radius:20px;font-size:13px;font-weight:900}
.logout{width:auto;padding:12px 26px;background:linear-gradient(135deg,#dc2626,#ef4444)}
.sug{background:#fffbeb;border:1px solid #fde68a;border-left:7px solid #f59e0b;padding:19px;border-radius:16px;margin:14px 0}
.sug.done{background:#ecfdf5;border-color:#a7f3d0;border-left-color:#16a34a}
.badge{background:#0f5aa6;color:#fff;padding:5px 13px;border-radius:20px;font-size:13px;font-weight:900}
.pend{background:#fef3c7;color:#92400e;padding:5px 13px;border-radius:20px;font-size:13px;font-weight:900}
.comp{background:#dcfce7;color:#14532d;padding:5px 13px;border-radius:20px;font-size:13px;font-weight:900}
.filters{display:grid;grid-template-columns:2fr 1fr 1fr;gap:10px}
@media(max-width:700px){.filters{grid-template-columns:1fr}.feat{grid-template-columns:1fr}}
a{color:#0f5aa6;font-weight:800;text-decoration:none}
footer{text-align:center;color:#5b7a94;padding:28px}
"""

def page(title, body):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Digital Suggestion Box</title><style>{CSS}</style></head><body>
<nav><div class="logo">📩 Digital <span>Suggestion Box</span></div>
<div class="navtag">SDC PROJECT &nbsp;•&nbsp; 100% ANONYMOUS &nbsp;•&nbsp; HOD | STAFF | STUDENT</div></nav>
<div class="wrap">{body}</div>
<footer>Digital Suggestion Box © 2026 • Anonymous Student Feedback Portal</footer>
</body></html>"""

def login_page(role, error=""):
    titles = {"student": "Student Login", "hod": "HOD Login", "staff": "Staff Login"}
    icons = {"student": "🎓", "hod": "👑", "staff": "🧑‍🏫"}
    tabs = "".join(f'<a class="{"on" if r==role else ""}" href="/login/{r}">{icons[r]} {r.title()}</a>' for r in ["student", "hod", "staff"])
    extra = {
        "student": '<p>New student? <a href="/register">Create your account →</a></p><p><a href="/forgot">🔑 Forgot Password?</a></p><p class="sub">Register only once. After that, login directly every time.</p>',
        "hod": '<p class="sub">Demo access: <b>hod / hod123</b></p>',
        "staff": '<p class="sub">Staff accounts are created by the HOD only.</p><p><a href="/forgot">🔑 Forgot Password?</a></p>'
    }[role]
    err = f'<div class="error">{escape(error)}</div>' if error else ""
    body = f"""<div class="split">
<div class="hero"><div><span class="pill">🔒 ANONYMOUS FEEDBACK SYSTEM</span>
<h1>Digital Suggestion Box</h1>
<h3>ANONYMOUS STUDENT FEEDBACK PORTAL</h3>
<p>An online portal where students submit complaints and suggestions anonymously, and the HOD and Staff review, act and mark them completed.</p>
<div class="feat">
<div><b>🕵️ Fully Anonymous</b><small>Only a secret code is shown</small></div>
<div><b>⚡ Live Tracking</b><small>Pending to Completed status</small></div>
<div><b>👑 HOD Control</b><small>Create and manage staff</small></div>
<div><b>📱 Any Device</b><small>Works on mobile and laptop</small></div>
</div></div></div>
<div class="card"><div class="tabs">{tabs}</div>
<h2>{icons[role]} {titles[role]}</h2>
<p class="sub">Welcome back. Please enter your username and password.</p>{err}
<form method="post"><input name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button>Login to Dashboard →</button></form>{extra}
<div class="notice">🔒 Student identity is never revealed to HOD or Staff.</div>
</div></div>"""
    return page(titles[role], body)

@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login/student")
    q = request.args.get("q", "").lower()
    status = request.args.get("status", "All")
    cat = request.args.get("cat", "All")
    db = get_db()
    all_rows = db.execute("SELECT * FROM suggestions ORDER BY id DESC").fetchall()
    rows = [r for r in all_rows
            if (status == "All" or r["status"] == status)
            and (cat == "All" or r["category"] == cat)
            and (q in r["text"].lower() or q in r["code"].lower() or q in r["category"].lower())]
    total = len(all_rows)
    pending = sum(1 for r in all_rows if r["status"] == "Pending")
    done = total - pending
    rate = round(done * 100 / total) if total else 0
    cats = ["All", "Complaint", "Suggestion", "Facility - Water / Light / Toilet", "Teaching", "Canteen", "Fees", "Examination", "Other"]
    h = f"""<div class="panel"><div class="top">
<div style="display:flex;gap:15px;align-items:center">
<div class="avatar">{escape(session['name'][0].upper())}</div>
<div><h2 style="margin:0">Welcome, {escape(session['name'])}</h2>
<span class="rolebadge">{session['role'].upper()} DASHBOARD</span></div></div>
<a href="/logout"><button class="logout">Logout</button></a></div></div>
<div class="stats">
<div class="stat s1"><small>📋 TOTAL SUGGESTIONS</small><div>{total}</div></div>
<div class="stat s2"><small>⏳ PENDING</small><div>{pending}</div></div>
<div class="stat s3"><small>✅ COMPLETED</small><div>{done}</div></div>
<div class="stat s4"><small>📈 SUCCESS RATE</small><div>{rate}%</div></div></div>"""
    if session["role"] == "hod":
        h += """<div class="panel"><h2>👑 HOD Control Panel</h2>
<p><a href="/create_staff">➕ Create Staff Account</a> &nbsp;&nbsp;|&nbsp;&nbsp; <a href="/all_staff">👥 View Staff List</a></p>
<p class="sub">Student names are never visible. Only the secret code, category and message are shown.</p></div>"""
    if session["role"] == "student":
        h += """<div class="panel"><h2>✍️ Submit a Suggestion</h2>
<div class="notice">🔒 Your name will not be shown to HOD or Staff.</div>
<form method="post" action="/add">
<select name="category"><option>Complaint</option><option>Suggestion</option>
<option>Facility - Water / Light / Toilet</option><option>Teaching</option>
<option>Canteen</option><option>Fees</option><option>Examination</option><option>Other</option></select>
<textarea name="text" rows="4" placeholder="Write your problem or suggestion freely..." required></textarea>
<button class="green">Submit Anonymously 🚀</button></form></div>"""
    h += f"""<div class="panel"><h2>📋 Suggestions Board</h2>
<form method="get"><div class="filters">
<input name="q" placeholder="🔍 Search by code, category or message..." value="{escape(request.args.get('q',''))}">
<select name="status">{''.join(f'<option {"selected" if status==s else ""}>{s}</option>' for s in ["All","Pending","Completed"])}</select>
<select name="cat">{''.join(f'<option {"selected" if cat==c else ""}>{c}</option>' for c in cats)}</select>
</div><button>Apply Search & Filter</button></form>"""
    if not rows:
        h += "<p>No suggestions found.</p>"
    for r in rows:
        cls = "done" if r["status"] == "Completed" else ""
        st = '<span class="comp">✅ Completed</span>' if r["status"] == "Completed" else '<span class="pend">⏳ Pending</span>'
        btn = ""
        if session["role"] in ["hod", "staff"] and r["status"] == "Pending":
            btn += f'<br><a href="/done/{r["id"]}">✅ Mark as Completed</a>'
        if session["role"] == "hod":
            btn += f' &nbsp;|&nbsp; <a href="/delete/{r["id"]}">🗑️ Delete</a>'
        solved = f'<br><small>✅ Solved by: <b>{escape(r["solved_by"])}</b></small>' if r["solved_by"] else ""
        h += f"""<div class="sug {cls}"><span class="badge">#{escape(r['code'])}</span>
<b>{escape(r['category'])}</b> &nbsp;{st}
<p style="font-size:17px">{escape(r['text'])}</p>
<small>🕒 {escape(r['time'])}</small>{solved}{btn}</div>"""
    return page("Dashboard", h + "</div>")

@app.route("/login")
def login_home():
    return redirect("/login/student")

@app.route("/login/<role>", methods=["GET", "POST"])
def login(role):
    if role not in ["student", "hod", "staff"]:
        return redirect("/login/student")
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        password = request.form["password"].strip()
        db = get_db()
        u = db.execute("SELECT * FROM users WHERE lower(username)=? AND password=? AND role=?",
                       (username, password, role)).fetchone()
        if u:
            session.permanent = True
            session["user"] = u["username"]; session["name"] = u["name"]; session["role"] = u["role"]
            return redirect("/")
        return login_page(role, "Wrong username or password, or wrong login page. Students must use Student Login and HOD must use HOD Login.")
    return login_page(role)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        username = request.form["username"].strip().lower()
        password = request.form["password"].strip()
        db = get_db()
        if db.execute("SELECT * FROM users WHERE lower(username)=?", (username,)).fetchone():
            return page("Register", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>🎓 Student Register</h2>
<div class="error">This username is already registered. Please do not register again, login directly.</div>
<a href="/login/student"><button>Go to Student Login →</button></a></div>""")
        db.execute("INSERT INTO users (name,username,password,role) VALUES (?,?,?,?)",
                   (name, username, password, "student"))
        db.commit()
        session.permanent = True
        session["user"] = username; session["name"] = name; session["role"] = "student"
        return redirect("/")
    return page("Register", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>🎓 Create Student Account</h2>
<p class="sub">Register only once. After registration, you will enter the dashboard directly.</p>
<form method="post"><input name="name" placeholder="Full Name" required>
<input name="username" placeholder="Create Username" required>
<input type="password" name="password" placeholder="Create Password" required>
<button class="green">Register and Enter Dashboard →</button></form>
<p>Already registered? <a href="/login/student">Student Login →</a></p></div>""")

@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        name = request.form["name"].strip().lower()
        newpass = request.form["password"].strip()
        db = get_db()
        u = db.execute("SELECT * FROM users WHERE lower(username)=? AND lower(name)=?",
                       (username, name)).fetchone()
        if not u:
            return page("Forgot Password", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>🔑 Forgot Password</h2>
<div class="error">Username or Full Name is wrong. Please check and try again.</div>
<a href="/forgot"><button>Try Again</button></a></div>""")
        db.execute("UPDATE users SET password=? WHERE id=?", (newpass, u["id"]))
        db.commit()
        return page("Forgot Password", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>✅ Password Changed</h2>
<div class="notice">Your new password is saved. Now login with your new password.</div><br>
<a href="/login/student"><button>Go to Student Login →</button></a></div>""")
    return page("Forgot Password", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>🔑 Forgot Password</h2>
<p class="sub">Enter your username and the full name you used while registering.</p>
<form method="post"><input name="username" placeholder="Your Username" required>
<input name="name" placeholder="Your Full Name" required>
<input type="password" name="password" placeholder="Create New Password" required>
<button class="green">Change My Password →</button></form>
<p>Remember your password? <a href="/login/student">Student Login →</a></p></div>""")

@app.route("/create_staff", methods=["GET", "POST"])
def create_staff():
    if session.get("role") != "hod":
        return redirect("/")
    if request.method == "POST":
        db = get_db()
        try:
            db.execute("INSERT INTO users (name,username,password,role) VALUES (?,?,?,?)",
                       (request.form["name"].strip(), request.form["username"].strip().lower(),
                        request.form["password"].strip(), "staff"))
            db.commit(); return redirect("/all_staff")
        except:
            return page("Create Staff", '<div class="card"><div class="error">Username already exists.</div><a href="/create_staff">Try Again</a></div>')
    return page("Create Staff", """<div class="card" style="max-width:560px;margin:30px auto">
<h2>➕ Create Staff Account</h2><p class="sub">Only the HOD can create staff accounts.</p>
<form method="post"><input name="name" placeholder="Staff Full Name" required>
<input name="username" placeholder="Staff Username" required>
<input type="password" name="password" placeholder="Staff Password" required>
<button>Create Staff Account</button></form><a href="/">← Back to Dashboard</a></div>""")

@app.route("/all_staff")
def all_staff():
    if session.get("role") != "hod":
        return redirect("/")
    db = get_db()
    staff = db.execute("SELECT * FROM users WHERE role='staff'").fetchall()
    h = '<div class="panel"><h2>👥 Staff Members</h2>'
    if not staff:
        h += "<p>No staff accounts yet.</p>"
    for s in staff:
        h += f'<div class="sug done"><b>{escape(s["name"])}</b> • @{escape(s["username"])} &nbsp; <a href="/del_user/{s["id"]}">🗑️ Delete</a></div>'
    return page("Staff List", h + '<a href="/">← Back to Dashboard</a></div>')

@app.route("/del_user/<int:uid>")
def del_user(uid):
    if session.get("role") == "hod":
        db = get_db(); db.execute("DELETE FROM users WHERE id=?", (uid,)); db.commit()
    return redirect("/all_staff")

@app.route("/add", methods=["POST"])
def add():
    if session.get("role") != "student":
        return redirect("/")
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    db = get_db()
    db.execute("INSERT INTO suggestions (code,category,text,status,time,solved_by) VALUES (?,?,?,?,?,?)",
               (code, request.form["category"], request.form["text"], "Pending",
                datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p"), ""))
    db.commit()
    return redirect("/")

@app.route("/done/<int:sid>")
def done(sid):
    if session.get("role") in ["hod", "staff"]:
        db = get_db()
        db.execute("UPDATE suggestions SET status='Completed', solved_by=? WHERE id=?", (session["name"], sid))
        db.commit()
    return redirect("/")

@app.route("/delete/<int:sid>")
def delete(sid):
    if session.get("role") == "hod":
        db = get_db(); db.execute("DELETE FROM suggestions WHERE id=?", (sid,)); db.commit()
    return redirect("/")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login/student")

if __name__ == "__main__":
    app.run(debug=True)
