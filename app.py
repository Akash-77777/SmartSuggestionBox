import os, sqlite3, datetime, random, string
from flask import Flask, request, redirect, session, g

app = Flask(__name__)
app.secret_key = "SDC-SMART-BOX-2026-PRO"
DB = "suggestion.db"

# ---------- DATABASE ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db: db.close()

def init_db():
    db = sqlite3.connect(DB)
    db.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL, role TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS suggestions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE, category TEXT, text TEXT,
        status TEXT DEFAULT 'Pending', time TEXT, solved_by TEXT)""")
    try:
        db.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                   ("HOD Admin","hod","hod123","hod"))
    except: pass
    db.commit(); db.close()
init_db()

# ---------- DESIGN ----------
def layout(title, body):
    return f"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Smart Suggestion Box</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;font-family:'Segoe UI',Arial;background:#f0f2f5;color:#1c1e21}}
.nav{{background:#0b2a4a;color:#fff;padding:16px 20px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0}}
.nav b{{font-size:19px}} .nav a{{color:#fff;text-decoration:none;background:#ffffff22;padding:8px 14px;border-radius:20px}}
.wrap{{max-width:720px;margin:20px auto;padding:0 14px}}
.card{{background:#fff;padding:20px;border-radius:16px;box-shadow:0 2px 12px #0001;margin-bottom:16px}}
input,select,textarea{{width:100%;padding:13px;margin:8px 0;border:1px solid #ddd;border-radius:10px;font-size:15px;outline:none}}
input:focus,textarea:focus{{border-color:#0b5ed7}}
.btn{{background:#0b5ed7;color:#fff;border:none;padding:13px;border-radius:10px;width:100%;font-size:16px;font-weight:600;cursor:pointer}}
.btn:hover{{background:#084aab}} .btn-green{{background:#198754}} .btn-green:hover{{background:#146c43}}
.badge{{background:#0b5ed7;color:#fff;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700}}
.badge-done{{background:#198754}} .badge-pending{{background:#ffc107;color:#000}}
.sug{{border-left:5px solid #ffc107}} .sug.done{{border-left-color:#198754}}
.stat{{display:inline-block;background:#eef2ff;padding:12px 18px;border-radius:12px;margin:5px;font-weight:700}}
.hod-box{{background:#fff3cd;border:1px solid #ffe69c}} .anon{{background:#e7f6ec;border:1px solid #a3d9b1;color:#146c43;padding:12px;border-radius:10px;text-align:center;font-weight:600}}
.small{{color:#666;font-size:13px}} a{{color:#0b5ed7;text-decoration:none}} h2{{margin:0 0 10px}}
.footer{{text-align:center;color:#888;font-size:12px;padding:20px}}
</style></head><body>
<div class="nav"><b>📩 Smart Suggestion Box</b><span>SDC Project • Anonymous</span></div>
<div class="wrap">{body}</div><div class="footer">Smart Suggestion Box © 2026 • 100% Anonymous • HOD | Staff | Student</div></body></html>"""

# ---------- HOME ----------
@app.route("/")
def home():
    if "user" not in session: return redirect("/login")
    db = get_db()
    rows = db.execute("SELECT * FROM suggestions ORDER BY id DESC").fetchall()
    total=len(rows); pending=sum(1 for r in rows if r["status"]=="Pending"); done=total-pending
    h = f"""<div class="card"><div style="display:flex;justify-content:space-between"><b>👋 Hi, {session['name']}</b><span class="badge">{session['role'].upper()}</span></div>
    <p class="small">Role: {session['role']} | <a href="/logout">Logout</a></p>
    <div style="text-align:center"><span class="stat">📩 Total: {total}</span><span class="stat">⏳ Pending: {pending}</span><span class="stat">✅ Solved: {done}</span></div></div>"""

    if session["role"]=="hod":
        h += """<div class="card hod-box"><h2>👑 HOD Control Panel</h2>
        <p>🔔 <b>Live:</b> Page har 30 sec me khud refresh hoga. Student ka naya suggestion yahi aayega.</p>
        <p><a href="/create_staff">➕ Naya Staff Banao</a> &nbsp; | &nbsp; <a href="/all_staff">👥 Staff List</a></p>
        <p class="small">⚠️ HOD ko bhi student ka naam NAHI dikhega. Sirf Secret Code dikhega.</p></div>
        <script>setTimeout(()=>location.reload(),30000)</script>"""

    if session["role"]=="student":
        h += """<div class="card"><h2>✍️ Suggestion / Complaint Bhejo</h2>
        <div class="anon">🔒 100% ANONYMOUS - Tumhara naam HOD / Staff ko kabhi nahi dikhega</div>
        <form method="post" action="/add"><select name="category" required>
        <option value="">-- Category Chuno --</option><option>Complaint</option><option>Suggestion</option>
        <option>Facility - Washroom / Water / Light</option><option>Teaching / Faculty</option>
        <option>Canteen / Library</option><option>Exam / Fees</option><option>Other</option></select>
        <textarea name="text" rows="4" placeholder="Apni taklif ya suggestion detail me likho..." required></textarea>
        <button class="btn btn-green">🚀 Submit Anonymously</button></form></div>"""

    h += "<h2>📋 All Suggestions</h2>"
    if not rows: h += "<div class='card'>Abhi koi suggestion nahi hai.</div>"
    for r in rows:
        cls="done" if r["status"]=="Completed" else ""
        badge = "badge-done" if r["status"]=="Completed" else "badge-pending"
        btn=""
        if session["role"] in ["hod","staff"] and r["status"]=="Pending":
            btn=f"<br><br><a href='/done/{r['id']}' style='background:#198754;color:#fff;padding:8px 14px;border-radius:8px'>✅ Mark as Completed</a>"
        if session["role"]=="hod":
            btn+=f" &nbsp; <a href='/delete/{r['id']}' style='color:red'>🗑️ Delete</a>"
        solved=f"<br><span class='small'>✅ Solved By: {r['solved_by']}</span>" if r["solved_by"] else ""
        h+=f"""<div class="card sug {cls}"><span class="badge {badge}">{r['code']}</span> <b>{r['category']}</b> - {r['status']}
        <p>{r['text']}</p><span class="small">🕒 {r['time']}</span>{solved}{btn}</div>"""
    return layout("Dashboard", h)

# ---------- LOGIN / REGISTER ----------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        db=get_db(); u=db.execute("SELECT * FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"])).fetchone()
        if u:
            session["user"]=u["username"]; session["name"]=u["name"]; session["role"]=u["role"]
            return redirect("/")
        return layout("Login","<div class='card'><p style='color:red'>❌ Galat Username / Password</p><a href='/login'>Wapas Try Karo</a></div>")
    return layout("Login","""<div class="card"><h2>🔐 Login</h2>
    <form method="post"><input name="username" placeholder="Username" required>
    <input type="password" name="password" placeholder="Password" required><button class="btn">Login</button></form>
    <p>Demo HOD: <b>hod / hod123</b></p><hr>
    <p>Student ho? <a href="/register"><b>Register Karo →</b></a></p>
    <p class="small">Staff ka account sirf HOD banayega.</p></div>
    <div class="card anon">🔒 Student ka naam kabhi show nahi hoga - Full Anonymous System</div>""")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        db=get_db()
        try:
            db.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                (request.form["name"],request.form["username"],request.form["password"],"student")); db.commit()
            return redirect("/login")
        except: return layout("Register","<div class='card'><p style='color:red'>Username pehle se hai!</p><a href='/register'>Wapas</a></div>")
    return layout("Register","""<div class="card"><h2>🎓 Student Register</h2>
    <p class="small">Ye naam sirf login ke liye hai. Suggestion me kabhi nahi dikhega.</p>
    <form method="post"><input name="name" placeholder="Poora Naam" required>
    <input name="username" placeholder="Username banao (e.g. rahul123)" required>
    <input type="password" name="password" placeholder="Password" required>
    <button class="btn">Register</button></form><a href="/login">Already account? Login</a></div>""")

# ---------- HOD: STAFF ----------
@app.route("/create_staff", methods=["GET","POST"])
def create_staff():
    if session.get("role")!="hod": return redirect("/")
    if request.method=="POST":
        db=get_db()
        try:
            db.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                (request.form["name"],request.form["username"],request.form["password"],"staff")); db.commit()
            return redirect("/")
        except: return layout("Staff","<div class='card'><p style='color:red'>Username pehle se hai!</p><a href='/create_staff'>Wapas</a></div>")
    return layout("Create Staff","""<div class="card"><h2>➕ Naya Staff Banao (Sirf HOD)</h2>
    <form method="post"><input name="name" placeholder="Staff ka Naam" required>
    <input name="username" placeholder="Username" required>
    <input type="password" name="password" placeholder="Password" required>
    <button class="btn">Staff Banao</button></form><a href="/">← Home</a></div>""")

@app.route("/all_staff")
def all_staff():
    if session.get("role")!="hod": return redirect("/")
    db=get_db(); staff=db.execute("SELECT * FROM users WHERE role='staff'").fetchall()
    h="<div class='card'><h2>👥 Staff List</h2>"
    if not staff: h+="<p>Koi staff nahi hai.</p>"
    for s in staff: h+=f"<p><b>{s['name']}</b> - {s['username']} &nbsp; <a href='/del_user/{s['id']}' style='color:red'>Delete</a></p>"
    return layout("Staff List", h+"<a href='/'>← Home</a></div>")

@app.route("/del_user/<int:uid>")
def del_user(uid):
    if session.get("role")=="hod":
        db=get_db(); db.execute("DELETE FROM users WHERE id=?",(uid,)); db.commit()
    return redirect("/all_staff")

# ---------- ACTIONS ----------
@app.route("/add", methods=["POST"])
def add():
    if session.get("role")!="student": return redirect("/")
    code="".join(random.choices(string.ascii_uppercase+string.digits, k=6))
    db=get_db(); db.execute("INSERT INTO suggestions(code,category,text,status,time,solved_by) VALUES(?,?,?,?,?,?)",
        (code,request.form["category"],request.form["text"],"Pending",
         datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p"),"")); db.commit()
    return redirect("/")

@app.route("/done/<int:sid>")
def done(sid):
    if session.get("role") in ["hod","staff"]:
        db=get_db(); db.execute("UPDATE suggestions SET status='Completed', solved_by=? WHERE id=?",(session["name"],sid)); db.commit()
    return redirect("/")

@app.route("/delete/<int:sid>")
def delete(sid):
    if session.get("role")=="hod":
        db=get_db(); db.execute("DELETE FROM suggestions WHERE id=?",(sid,)); db.commit()
    return redirect("/")

@app.route("/logout")
def logout(): session.clear(); return redirect("/login")

if __name__=="__main__":
    port=int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0", port=port, debug=True)