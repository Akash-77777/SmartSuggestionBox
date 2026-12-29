"""
Digital Suggestion Box
Lingaraj Appa Engineering College, Bidar
AICTE Approved and Affiliated to Visvesvaraya Technological University (VTU)

Features:
- Student registration with USN validation
- Password must be between 5 and 16 characters
- Student login, forgot password, and suggestion submission
- Admin can solve and reply, keep a suggestion under review, or reject it
- The admin reply is visible to the student who submitted the suggestion
- Admin dashboard shows the registered student count only
- Supported branches: CSE, AIML, ECE, Mechanical, EEE, and Civil Engineering
"""

from flask import Flask, request, session, redirect, send_from_directory
import sqlite3
import re
import os

app = Flask(__name__)
app.secret_key = "laec_digital_suggestion_box_2026"

ADMIN_USERNAME = "Laec"
ADMIN_PASSWORD = "Laec@123"

BRANCHES = {
    "CS": "Computer Science and Engineering",
    "AI": "Artificial Intelligence and Machine Learning",
    "EC": "Electronics and Communication Engineering",
    "ME": "Mechanical Engineering",
    "EE": "Electrical and Electronics Engineering",
    "CV": "Civil Engineering",
}

def get_database():
    """Return a database connection."""
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    """Create the required tables if they do not exist."""
    connection = get_database()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            usn TEXT UNIQUE NOT NULL,
            branch TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS suggestions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usn TEXT NOT NULL,
            name TEXT NOT NULL,
            branch TEXT NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            admin_reply TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    try:
        connection.execute(
            "ALTER TABLE suggestions ADD COLUMN admin_reply TEXT DEFAULT ''"
        )
    except sqlite3.OperationalError:
        pass
    connection.commit()
    connection.close()

initialize_database()

@app.route("/banner.jpg")
def college_banner():
    """Serve the college banner image."""
    return send_from_directory(".", "Laec.png")

def is_valid_password(password):
    """Password must contain 5 to 16 characters."""
    return 5 <= len(password) <= 16

def status_badge(status):
    """Return a coloured status badge."""
    css_class = status.replace(" ", "-")
    return f'<span class="badge badge-{css_class}">{status}</span>'

def render_page(title, content):
    """Render a complete page with the common professional layout."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | LAEC, Bidar</title>
<style>
* {{ box-sizing: border-box; font-family: 'Segoe UI', Arial, sans-serif; }}
body {{ margin: 0; min-height: 100vh; display: flex; flex-direction: column;
       background: linear-gradient(160deg, #eaf1fb, #f7faff 55%, #e3edfb); }}
.topbar {{ background: linear-gradient(90deg, #062a5e, #0b4fa3); color: #ffffff;
          text-align: center; padding: 9px; font-size: 13px; letter-spacing: .6px; }}
.banner {{ background: #ffffff; text-align: center; padding: 10px 0 4px;
          box-shadow: 0 2px 14px rgba(6,42,94,.12); }}
.banner img {{ width: 100%; max-width: 1150px; display: block; margin: auto; }}
.header {{ text-align: center; padding: 18px 14px 4px; }}
.header h1 {{ margin: 0; color: #062a5e; font-size: 30px; }}
.header .line {{ width: 74px; height: 4px; background: #f59e0b;
                border-radius: 4px; margin: 11px auto; }}
.header h2 {{ margin: 0; color: #0b5ed7; font-size: 20px; font-weight: 600; }}
.header p {{ color: #5b6b82; margin: 7px 0 0; font-size: 14px; }}
.container {{ flex: 1; width: 100%; max-width: 620px;
             margin: 22px auto 30px; padding: 0 14px; }}
.card {{ background: #ffffff; padding: 28px; border-radius: 18px;
        box-shadow: 0 12px 34px rgba(6,42,94,.15);
        border-top: 5px solid #0b5ed7; }}
.card h3 {{ margin: 0 0 18px; color: #062a5e; font-size: 21px; }}
label {{ font-weight: 600; color: #33475f; font-size: 14px; }}
input, select, textarea {{ width: 100%; padding: 12px 13px; margin: 6px 0 15px;
    border: 1.5px solid #c7d6ea; border-radius: 10px;
    font-size: 15px; background: #fbfdff; }}
input:focus, select:focus, textarea:focus {{ outline: none;
    border-color: #0b5ed7; box-shadow: 0 0 0 3px rgba(11,94,215,.13); }}
button, .button {{ display: block; width: 100%; padding: 13px; margin-top: 4px;
    background: linear-gradient(90deg, #0b5ed7, #083f96); color: #ffffff;
    border: 0; border-radius: 10px; font-size: 16px; font-weight: 700;
    text-align: center; text-decoration: none; cursor: pointer; }}
.button-secondary {{ background: #ffffff; color: #0b4fa3;
                    border: 2px solid #0b5ed7; margin-top: 11px; }}
.actions {{ display: flex; gap: 9px; }}
.actions button {{ flex: 1; padding: 11px 4px; font-size: 14px; }}
.btn-solve {{ background: linear-gradient(90deg, #16803c, #0e5c2a); }}
.btn-review {{ background: linear-gradient(90deg, #e08a00, #b56a00); }}
.btn-reject {{ background: linear-gradient(90deg, #c62828, #8e1414); }}
.error {{ background: #ffe7e7; color: #9b1111; padding: 12px;
         border-radius: 10px; margin-bottom: 14px; }}
.success {{ background: #e3f7e7; color: #14662a; padding: 12px;
           border-radius: 10px; margin-bottom: 14px; }}
.statistics {{ display: flex; gap: 14px; margin-bottom: 18px; }}
.statistic {{ flex: 1; background: linear-gradient(145deg, #eaf2ff, #ffffff);
             border: 1px solid #cfe0f7; padding: 18px 8px; border-radius: 14px;
             text-align: center; color: #5b6b82; font-size: 14px; }}
.statistic b {{ display: block; font-size: 36px; color: #062a5e; }}
.suggestion {{ background: #f5f9ff; border-left: 5px solid #f59e0b;
              padding: 15px; border-radius: 11px; margin: 13px 0; }}
.suggestion small {{ color: #68798f; }}
.reply {{ background: #eaf6ec; border: 1px solid #bfe3c8;
         padding: 12px; border-radius: 10px; margin-top: 11px; }}
.reply b {{ color: #14662a; }}
.badge {{ padding: 3px 9px; border-radius: 20px; font-size: 12px;
         font-weight: 700; background: #e8eef7; color: #40546e; }}
.badge-Pending {{ background: #fff3d6; color: #92580a; }}
.badge-Under-Review {{ background: #fff3d6; color: #92580a; }}
.badge-Solved {{ background: #dff3e4; color: #14662a; }}
.badge-Rejected {{ background: #ffe0e0; color: #9b1111; }}
.muted {{ color: #5b6b82; }}
footer {{ background: #062a5e; color: #dbe8fa; text-align: center;
         padding: 16px; font-size: 13px; line-height: 1.7; }}
</style>
</head>
<body>
<div class="topbar">SHARNBASWESHWAR VIDYA VARDHAK SANGHA'S, KALABURAGI</div>
<div class="banner">
    <img src="/banner.jpg" alt="Lingaraj Appa Engineering College, Bidar">
</div>
<div class="header">
    <h1>Lingaraj Appa Engineering College, Bidar</h1>
    <div class="line"></div>
    <h2>Digital Suggestion Box</h2>
    <p>AICTE Approved and VTU Affiliated &nbsp;|&nbsp; Your Voice, Our Improvement</p>
</div>
<div class="container"><div class="card">{content}</div></div>
<footer>Lingaraj Appa Engineering College, Bidar<br>
Digital Suggestion Box &copy; 2026. All Rights Reserved.</footer>
</body>
</html>"""

@app.route("/")
def home():
    """Display the home page."""
    if session.get("admin"):
        return redirect("/admin")
    if session.get("usn"):
        return redirect("/student")
    return render_page("Home", """
        <h3>Welcome</h3>
        <p class="muted">Please select your login type to continue.</p>
        <a class="button" href="/student-login">Student Login</a>
        <a class="button button-secondary" href="/register">Student Registration</a>
        <a class="button button-secondary" href="/admin-login">Admin Login</a>
    """)

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a new student after validating the USN and password."""
    message = ""
    if request.method == "POST":
        name = request.form["name"].strip()
        usn = request.form["usn"].strip().upper().replace(" ", "")
        password = request.form["password"]

        # Valid USN format: 3LA + admission year + branch code + roll number
        # Examples: 3LA25AI003, 3LA25CS120, 3LA24CS001
        match = re.match(
            r"^3LA(23|24|25|26)(CS|AI|EC|ME|EE|CV)[0-9][0-9][0-9]$", usn
        )

        if not match:
            message = ('<div class="error">Invalid USN. Please enter a valid '
                       'college USN, for example: 3LA25AI003.</div>')
        elif not is_valid_password(password):
            message = ('<div class="error">Password must be between '
                       '5 and 16 characters.</div>')
        else:
            try:
                connection = get_database()
                connection.execute(
                    "INSERT INTO students (name, usn, branch, password) "
                    "VALUES (?, ?, ?, ?)",
                    (name, usn, BRANCHES[match.group(2)], password),
                )
                connection.commit()
                connection.close()
                return redirect("/student-login")
            except sqlite3.IntegrityError:
                message = ('<div class="error">This USN is already registered. '
                           'Please login to continue.</div>')

    return render_page("Student Registration", message + """
        <h3>Student Registration</h3>
        <form method="post">
            <label>Full Name</label>
            <input name="name" placeholder="Enter your full name" required>
            <label>University Seat Number (USN)</label>
            <input name="usn" placeholder="Example: 3LA25AI003" required>
            <label>Password (5 to 16 characters)</label>
            <input type="password" name="password" minlength="5" maxlength="16"
                   placeholder="Create a password" required>
            <button type="submit">Register</button>
        </form>
        <a class="button button-secondary" href="/">Back to Home</a>
    """)

@app.route("/student-login", methods=["GET", "POST"])
def student_login():
    """Authenticate a registered student."""
    message = ""
    if request.method == "POST":
        usn = request.form["usn"].strip().upper().replace(" ", "")
        connection = get_database()
        student = connection.execute(
            "SELECT * FROM students WHERE usn = ? AND password = ?",
            (usn, request.form["password"]),
        ).fetchone()
        connection.close()

        if student:
            session.clear()
            session["usn"] = student["usn"]
            session["name"] = student["name"]
            session["branch"] = student["branch"]
            return redirect("/student")
        message = '<div class="error">Invalid USN or password. Please try again.</div>'

    return render_page("Student Login", message + """
        <h3>Student Login</h3>
        <form method="post">
            <label>University Seat Number (USN)</label>
            <input name="usn" placeholder="Example: 3LA25AI003" required>
            <label>Password</label>
            <input type="password" name="password"
                   placeholder="Enter your password" required>
            <button type="submit">Login</button>
        </form>
        <a class="button button-secondary" href="/forgot-password">Forgot Password?</a>
        <a class="button button-secondary" href="/register">New Student? Register Here</a>
    """)

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Reset the password of a registered student."""
    message = ""
    if request.method == "POST":
        if not is_valid_password(request.form["password"]):
            message = ('<div class="error">Password must be between '
                       '5 and 16 characters.</div>')
        else:
            usn = request.form["usn"].strip().upper().replace(" ", "")
            connection = get_database()
            cursor = connection.execute(
                "UPDATE students SET password = ? WHERE usn = ?",
                (request.form["password"], usn),
            )
            connection.commit()
            connection.close()
            if cursor.rowcount:
                message = ('<div class="success">Your password has been updated '
                           'successfully. Please login.</div>')
            else:
                message = ('<div class="error">USN not found. '
                           'Please register first.</div>')

    return render_page("Forgot Password", message + """
        <h3>Forgot Password</h3>
        <form method="post">
            <label>University Seat Number (USN)</label>
            <input name="usn" placeholder="Example: 3LA25AI003" required>
            <label>New Password (5 to 16 characters)</label>
            <input type="password" name="password" minlength="5" maxlength="16"
                   placeholder="Enter a new password" required>
            <button type="submit">Reset Password</button>
        </form>
        <a class="button button-secondary" href="/student-login">Back to Student Login</a>
    """)

@app.route("/student", methods=["GET", "POST"])
def student_dashboard():
    """Allow a student to submit suggestions and view admin replies."""
    if not session.get("usn"):
        return redirect("/student-login")

    message = ""
    if request.method == "POST":
        connection = get_database()
        connection.execute(
            "INSERT INTO suggestions "
            "(usn, name, branch, category, title, message) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (session["usn"], session["name"], session["branch"],
             request.form["category"], request.form["title"],
             request.form["message"]),
        )
        connection.commit()
        connection.close()
        message = ('<div class="success">Your suggestion has been '
                   'submitted successfully.</div>')

    connection = get_database()
    suggestions = connection.execute(
        "SELECT * FROM suggestions WHERE usn = ? ORDER BY id DESC",
        (session["usn"],),
    ).fetchall()
    connection.close()

    items = ""
    for row in suggestions:
        reply = ""
        if row["admin_reply"]:
            reply = (f'<div class="reply"><b>Admin Reply:</b><br>'
                     f'{row["admin_reply"]}</div>')
        items += (
            f'<div class="suggestion"><b>{row["title"]}</b> '
            f'{status_badge(row["status"])}<br>{row["message"]}<br>'
            f'<small>{row["category"]} | {row["created_at"]}</small>'
            f'{reply}</div>'
        )

    return render_page("Student Dashboard", message + f"""
        <h3>Welcome, {session['name']}</h3>
        <p class="muted"><b>USN:</b> {session['usn']}<br>
        <b>Branch:</b> {session['branch']}</p>
        <form method="post">
            <label>Category</label>
            <select name="category">
                <option>Academic</option>
                <option>Infrastructure</option>
                <option>Library</option>
                <option>Hostel</option>
                <option>Canteen</option>
                <option>Transport</option>
                <option>Other</option>
            </select>
            <label>Title</label>
            <input name="title" placeholder="Enter the suggestion title" required>
            <label>Your Suggestion</label>
            <textarea name="message" rows="5"
                      placeholder="Write your suggestion here..." required></textarea>
            <button type="submit">Submit Suggestion</button>
        </form>
        <h3 style="margin-top:26px">My Suggestions and Admin Replies</h3>
        {items or '<p class="muted">You have not submitted any suggestions yet.</p>'}
        <a class="button button-secondary" href="/logout">Logout</a>
    """)

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    """Authenticate the administrator."""
    message = ""
    if request.method == "POST":
        if (request.form["username"] == ADMIN_USERNAME
                and request.form["password"] == ADMIN_PASSWORD):
            session.clear()
            session["admin"] = True
            return redirect("/admin")
        message = '<div class="error">Invalid admin username or password.</div>'

    return render_page("Admin Login", message + """
        <h3>Admin Login</h3>
        <form method="post">
            <label>Username</label>
            <input name="username" placeholder="Enter admin username" required>
            <label>Password</label>
            <input type="password" name="password"
                   placeholder="Enter admin password" required>
            <button type="submit">Login</button>
        </form>
        <a class="button button-secondary" href="/">Back to Home</a>
    """)

@app.route("/admin")
def admin_dashboard():
    """Display statistics and manage all submitted suggestions."""
    if not session.get("admin"):
        return redirect("/admin-login")

    connection = get_database()
    total_students = connection.execute(
        "SELECT COUNT(*) AS total FROM students"
    ).fetchone()["total"]
    total_suggestions = connection.execute(
        "SELECT COUNT(*) AS total FROM suggestions"
    ).fetchone()["total"]
    suggestions = connection.execute(
        "SELECT * FROM suggestions ORDER BY id DESC"
    ).fetchall()
    connection.close()

    items = ""
    for row in suggestions:
        items += f"""
        <div class="suggestion">
            <b>{row['title']}</b> {status_badge(row['status'])}<br>
            {row['message']}<br>
            <small>{row['name']} | {row['usn']} | {row['branch']} |
            {row['category']} | {row['created_at']}</small>
            <form method="post" action="/admin/reply/{row['id']}"
                  style="margin-top:12px">
                <label>Admin Reply to Student</label>
                <textarea name="admin_reply" rows="3" required
                    placeholder="Write how the problem was solved, or the reason for rejection...">{row['admin_reply'] or ''}</textarea>
                <div class="actions">
                    <button class="btn-solve" name="status" value="Solved">
                        Solve and Reply</button>
                    <button class="btn-review" name="status" value="Under Review">
                        Under Review</button>
                    <button class="btn-reject" name="status" value="Rejected">
                        Reject</button>
                </div>
            </form>
        </div>"""

    return render_page("Admin Dashboard", f"""
        <h3>Admin Dashboard</h3>
        <div class="statistics">
            <div class="statistic"><b>{total_students}</b>Registered Students</div>
            <div class="statistic"><b>{total_suggestions}</b>Total Suggestions</div>
        </div>
        <h3>All Suggestions</h3>
        {items or '<p class="muted">No suggestions have been submitted yet.</p>'}
        <a class="button button-secondary" href="/logout">Logout</a>
    """)

@app.route("/admin/reply/<int:suggestion_id>", methods=["POST"])
def admin_reply(suggestion_id):
    """Save the admin reply and update the suggestion status."""
    if not session.get("admin"):
        return redirect("/admin-login")

    status = request.form["status"]
    if status not in ("Solved", "Under Review", "Rejected"):
        status = "Under Review"

    connection = get_database()
    connection.execute(
        "UPDATE suggestions SET status = ?, admin_reply = ? WHERE id = ?",
        (status, request.form["admin_reply"].strip(), suggestion_id),
    )
    connection.commit()
    connection.close()
    return redirect("/admin")

@app.route("/logout")
def logout():
    """Log out the current user."""
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
