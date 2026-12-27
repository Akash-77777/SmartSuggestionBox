from flask import Flask, request, session, redirect, send_from_directory
import sqlite3, re, os

app = Flask(__name__)
app.secret_key = "laec_secret_key_2026"
ADMIN_USER, ADMIN_PASS = "Laec", "Laec@123"
BRANCHES = {"CS":"CSE","AI":"AIML","EC":"ECE","ME":"Mechanical Engineering","EE":"EEE","CV":"Civil Engineering"}

def db():
    con = sqlite3.connect("database.db"); con.row_factory = sqlite3.Row; return con

def init_db():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, usn TEXT UNIQUE, branch TEXT, password TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS suggestions (id INTEGER PRIMARY KEY AUTOINCREMENT, usn TEXT, name TEXT, branch TEXT, category TEXT, title TEXT, message TEXT, status TEXT DEFAULT 'Pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    con.commit(); con.close()
init_db()

@app.route("/banner.jpg")
def banner(): return send_from_directory(".", "Laec.png")

def page(title, body):
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | LAEC Bidar</title>
<style>
*{{box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}}
body{{margin:0;min-height:100vh;background:linear-gradient(160deg,#eaf1fb,#f7faff 55%,#e3edfb);display:flex;flex-direction:column}}
.topbar{{background:linear-gradient(90deg,#062a5e,#0b4fa3);color:#fff;text-align:center;padding:9px;font-size:13px;letter-spacing:.6px}}
.banner{{background:#fff;text-align:center;padding:16px 12px 6px;box-shadow:0 2px 14px #062a5e1f}}
.banner img{{max-width:640px;width:96%;display:block;margin:auto}}
.head{{text-align:center;padding:20px 14px 4px}}
.head h1{{margin:0;color:#062a5e;font-size:30px}}
.head .line{{width:74px;height:4px;background:#f59e0b;border-radius:4px;margin:11px auto}}
.head h2{{margin:0;color:#0b5ed7;font-size:20px;font-weight:600}}
.head p{{color:#5b6b82;margin:7px 0 0;font-size:14px}}
.wrap{{flex:1;width:100%;max-width:600px;margin:22px auto 30px;padding:0 14px}}
.card{{background:#fff;padding:28px;border-radius:18px;box-shadow:0 12px 34px #062a5e26;border-top:5px solid #0b5ed7}}
.card h3{{margin:0 0 18px;color:#062a5e;font-size:21px}}
label{{font-weight:600;color:#33475f;font-size:14px}}
input,select,textarea{{width:100%;padding:12px 13px;margin:6px 0 15px;border:1.5px solid #c7d6ea;border-radius:10px;font-size:15px;background:#fbfdff}}
input:focus,select:focus,textarea:focus{{outline:none;border-color:#0b5ed7;box-shadow:0 0 0 3px #0b5ed722}}
button,.btn{{display:block;width:100%;padding:13px;background:linear-gradient(90deg,#0b5ed7,#083f96);color:#fff;border:0;border-radius:10px;font-size:16px;font-weight:700;text-align:center;text-decoration:none;cursor:pointer;margin-top:4px}}
button:hover,.btn:hover{{opacity:.92}}
.btn2{{background:#fff;color:#0b4fa3;border:2px solid #0b5ed7;margin-top:11px}}
.err{{background:#ffe7e7;color:#9b1111;padding:12px;border-radius:10px;margin-bottom:14px}}
.ok{{background:#e3f7e7;color:#14662a;padding:12px;border-radius:10px;margin-bottom:14px}}
.stats{{display:flex;gap:14px;margin-bottom:18px}}
.stat{{flex:1;background:linear-gradient(145deg,#eaf2ff,#fff);border:1px solid #cfe0f7;padding:18px 8px;border-radius:14px;text-align:center;color:#5b6b82;font-size:14px}}
.stat b{{display:block;font-size:36px;color:#062a5e}}
.item{{background:#f5f9ff;border-left:5px solid #f59e0b;padding:15px;border-radius:11px;margin:13px 0}}
.item small{{color:#68798f}}
.badge{{background:#fff3d6;color:#92580a;padding:3px 9px;border-radius:20px;font-size:12px;font-weight:700}}
footer{{background:#062a5e;color:#dbe8fa;text-align:center;padding:16px;font-size:13px;line-height:1.7}}
</style></head><body>
<div class="topbar">SHARNBASWESHWAR VIDYA VARDHAK SANGHA'S, KALABURAGI</div>
<div class="banner"><img src="/banner.jpg" alt="Lingaraj Appa Engineering College"></div>
<div class="head"><h1>Lingaraj Appa Engineering College, Bidar</h1><div class="line"></div>
<h2>Digital Suggestion Box</h2><p>AICTE Approved &amp; VTU Affiliated &nbsp;|&nbsp; Your Voice, Our Improvement</p></div>
<div class="wrap"><div class="card">{body}</div></div>
<footer>Lingaraj Appa Engineering College, Bidar<br>Digital Suggestion Box &copy; 2026</footer>
</body></html>"""

@app.route("/")
def home():
    if session.get("admin"): return redirect("/admin")
    if session.get("usn"): return redirect("/student")
    return page("Home", """<h3>Welcome</h3>
<p style="color:#5b6b82;margin-top:-8px">Please select your login type to continue.</p>
<a class="btn" href="/student-login">🎓 &nbsp;Student Login</a>
<a class="btn btn2" href="/register">📝 &nbsp;Student Register</a>
<a class="btn btn2" href="/admin-login">🔐 &nbsp;Admin Login</a>""")

@app.route("/register", methods=["GET","POST"])
def register():
    msg = ""
    if request.method == "POST":
        name, usn = request.form["name"].strip(), request.form["usn"].strip().upper()
        m = re.match(r"^3LA(23|24|25|26)(CS|AI|EC|ME|EE|CV)(\\d{{3}})$", usn)
        if not m: msg = '<div class="err">Invalid USN. Example: 3LA25AI001, 3LA25CS001, 3LA24CS001</div>'
        else:
            try:
                con = db(); con.execute("INSERT INTO students(name,usn,branch,password) VALUES(?,?,?,?)", (name, usn, BRANCHES[m.group(2)], request.form["password"])); con.commit(); con.close()
                return redirect("/student-login")
            except: msg = '<div class="err">This USN is already registered. Please login.</div>'
    return page("Student Register", msg + """<h3>Student Register</h3>
<form method="post"><label>Full Name</label><input name="name" placeholder="Enter your full name" required>
<label>USN</label><input name="usn" placeholder="3LA25AI001" required>
<label>Password</label><input type="password" name="password" placeholder="Create a password" required>
<button>Register</button></form><a class="btn btn2" href="/">Back to Home</a>""")

@app.route("/student-login", methods=["GET","POST"])
def student_login():
    msg = ""
    if request.method == "POST":
        con = db(); s = con.execute("SELECT * FROM students WHERE usn=? AND password=?", (request.form["usn"].strip().upper(), request.form["password"])).fetchone(); con.close()
        if s:
            session.clear(); session.update(usn=s["usn"], name=s["name"], branch=s["branch"]); return redirect("/student")
        msg = '<div class="err">Invalid USN or password.</div>'
    return page("Student Login", msg + """<h3>Student Login</h3>
<form method="post"><label>USN</label><input name="usn" placeholder="3LA25AI001" required>
<label>Password</label><input type="password" name="password" placeholder="Enter your password" required>
<button>Login</button></form>
<a class="btn btn2" href="/forgot-password">Forgot Password?</a>
<a class="btn btn2" href="/register">New Student? Register</a>""")

@app.route("/forgot-password", methods=["GET","POST"])
def forgot():
    msg = ""
    if request.method == "POST":
        con = db(); cur = con.execute("UPDATE students SET password=? WHERE usn=?", (request.form["password"], request.form["usn"].strip().upper())); con.commit(); con.close()
        msg = '<div class="ok">Password updated successfully. Please login.</div>' if cur.rowcount else '<div class="err">USN not found.</div>'
    return page("Forgot Password", msg + """<h3>Forgot Password</h3>
<form method="post"><label>USN</label><input name="usn" placeholder="3LA25AI001" required>
<label>New Password</label><input type="password" name="password" required>
<button>Reset Password</button></form><a class="btn btn2" href="/student-login">Back to Login</a>""")

@app.route("/student", methods=["GET","POST"])
def student():
    if not session.get("usn"): return redirect("/student-login")
    msg = ""
    if request.method == "POST":
        con = db(); con.execute("INSERT INTO suggestions(usn,name,branch,category,title,message) VALUES(?,?,?,?,?,?)",
            (session["usn"], session["name"], session["branch"], request.form["category"], request.form["title"], request.form["message"]))
        con.commit(); con.close(); msg = '<div class="ok">✅ Suggestion submitted successfully.</div>'
    con = db(); rows = con.execute("SELECT * FROM suggestions WHERE usn=? ORDER BY id DESC", (session["usn"],)).fetchall(); con.close()
    items = "".join(f'<div class="item"><b>{r["title"]}</b> <span class="badge">{r["status"]}</span><br>{r["message"]}<br><small>{r["category"]} | {r["created_at"]}</small></div>' for r in rows)
    return page("Student Dashboard", msg + f"""<h3>Welcome, {session['name']}</h3>
<p style="color:#5b6b82;margin-top:-8px"><b>USN:</b> {session['usn']} &nbsp;|&nbsp; <b>Branch:</b> {session['branch']}</p>
<form method="post"><label>Category</label>
<select name="category"><option>Academic</option><option>Infrastructure</option><option>Library</option><option>Hostel</option><option>Canteen</option><option>Transport</option><option>Other</option></select>
<label>Title</label><input name="title" placeholder="Suggestion title" required>
<label>Your Suggestion</label><textarea name="message" rows="5" placeholder="Write your suggestion here..." required></textarea>
<button>Submit Suggestion</button></form>
<h3 style="margin-top:26px">My Suggestions</h3>{items or '<p style="color:#5b6b82">No suggestions yet.</p>'}
<a class="btn btn2" href="/logout">Logout</a>""")

@app.route("/admin-login", methods=["GET","POST"])
def admin_login():
    msg = ""
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session.clear(); session["admin"] = True; return redirect("/admin")
        msg = '<div class="err">Invalid admin username or password.</div>'
    return page("Admin Login", msg + """<h3>Admin Login</h3>
<form method="post"><label>Username</label><input name="username" required>
<label>Password</label><input type="password" name="password" required>
<button>Login</button></form><a class="btn btn2" href="/">Back to Home</a>""")

@app.route("/admin")
def admin():
    if not session.get("admin"): return redirect("/admin-login")
    con = db()
    ts = con.execute("SELECT COUNT(*) c FROM students").fetchone()["c"]
    tg = con.execute("SELECT COUNT(*) c FROM suggestions").fetchone()["c"]
    rows = con.execute("SELECT * FROM suggestions ORDER BY id DESC").fetchall(); con.close()
    items = "".join(f'<div class="item"><b>{r["title"]}</b> <span class="badge">{r["status"]}</span><br>{r["message"]}<br><small>{r["name"]} | {r["usn"]} | {r["branch"]} | {r["category"]} | {r["created_at"]}</small><br><a href="/admin/status/{r["id"]}/Reviewed">Mark Reviewed</a> &nbsp;|&nbsp; <a href="/admin/status/{r["id"]}/Resolved">Mark Resolved</a></div>' for r in rows)
    return page("Admin Dashboard", f"""<h3>Admin Dashboard</h3>
<div class="stats"><div class="stat"><b>{ts}</b>Registered Students</div>
<div class="stat"><b>{tg}</b>Total Suggestions</div></div>
<h3>All Suggestions</h3>{items or '<p style="color:#5b6b82">No suggestions yet.</p>'}
<a class="btn btn2" href="/logout">Logout</a>""")

@app.route("/admin/status/<int:sid>/<status>")
def status(sid, status):
    if not session.get("admin"): return redirect("/admin-login")
    con = db(); con.execute("UPDATE suggestions SET status=? WHERE id=?", (status, sid)); con.commit(); con.close()
    return redirect("/admin")

@app.route("/logout")
def logout(): session.clear(); return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
