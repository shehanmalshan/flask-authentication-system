from flask import Flask, render_template_string, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import smtplib
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# app setup
app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

# email settings (use gmail app password)
SENDER_EMAIL = "shehaninfo505@gmail.com"
SENDER_PASSWORD = "YOUR_APP_PASSWORD"

# districts for dropdown
DISTRICTS = [
    "Colombo", "Gampaha", "Kalutara", "Kandy", "Matale", "Nuwara Eliya",
    "Galle", "Matara", "Hambantota", "Jaffna", "Kilinochchi", "Mannar",
    "Mullaitivu", "Vavuniya", "Puttalam", "Kurunegala", "Anuradhapura",
    "Polonnaruwa", "Badulla", "Monaragala", "Ratnapura", "Kegalle",
    "Trincomalee", "Batticaloa", "Ampara"
]

# user table


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reg_no = db.Column(db.String(20), unique=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(100), unique=True)
    mobile = db.Column(db.String(15))
    district = db.Column(db.String(50))
    role = db.Column(db.String(20))
    password = db.Column(db.String(200))  # stored as hash


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# create database if not exists
with app.app_context():
    db.create_all()


# generate registration number
def generate_reg_no(role):
    prefix = {
        "Student": "ST",
        "Undergraduate": "UG",
        "Professional": "PF"
    }[role]

    count = User.query.filter_by(role=role).count() + 1
    return f"{prefix}{count:04d}"


# send email function
def send_email(to, subject, body):
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(SENDER_EMAIL, SENDER_PASSWORD)
    server.send_message(msg)
    server.quit()


# check admin role
def is_admin():
    return current_user.is_authenticated and current_user.role == "Professional"


# base html template
BASE_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }}</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
.card { border-radius: 14px; }
.alert { border-radius: 8px; }
.logo { width:80px; margin-bottom:10px; }
</style>
</head>
<body class="bg-light">

<nav class="navbar navbar-dark bg-dark">
<div class="container justify-content-center">
<span class="navbar-brand">CircuitMind Institute</span>
</div>
</nav>

<div class="container d-flex justify-content-center align-items-center" style="min-height:90vh">
{{ body | safe }}
</div>

</body>
</html>
"""

# register


@app.route("/", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        if request.form["password"] != request.form["confirm"]:
            error = "Passwords do not match"
        elif User.query.filter_by(email=request.form["email"]).first():
            error = "Email already registered"
        else:
            user = User(
                reg_no=generate_reg_no(request.form["role"]),
                first_name=request.form["fname"],
                last_name=request.form["lname"],
                email=request.form["email"],
                mobile=request.form["mobile"],
                district=request.form["district"],
                role=request.form["role"],
                password=generate_password_hash(request.form["password"])
            )
            db.session.add(user)
            db.session.commit()

            send_email(
                user.email,
                "Registration Successful",
                f"Hello {user.first_name},\nYour Registration No: {user.reg_no}"
            )
            return redirect("/login")

    body = f"""
<div class="card p-4 shadow" style="max-width:520px;width:100%">
<div class="text-center">
<img src="/static/logo.jpg" class="logo">
</div>

<h4 class="text-center mb-3">Create Account</h4>
{f'<div class="alert alert-danger text-center">{error}</div>' if error else ''}

<form method="post">
<input class="form-control mb-2" name="fname" placeholder="First Name" required>
<input class="form-control mb-2" name="lname" placeholder="Last Name" required>
<input class="form-control mb-2" name="email" placeholder="Email" required>
<input class="form-control mb-2" name="mobile" placeholder="Mobile Number" required>
<select class="form-control mb-2" name="district">
{''.join([f"<option>{d}</option>" for d in DISTRICTS])}
</select>
<select class="form-control mb-2" name="role">
<option>Student</option>
<option>Undergraduate</option>
<option>Professional</option>
</select>
<input class="form-control mb-2" type="password" name="password" placeholder="Password" required>
<input class="form-control mb-3" type="password" name="confirm" placeholder="Confirm Password" required>
<button class="btn btn-success w-100">Register</button>
</form>

<div class="text-center mt-3">
Already have an account? <a href="/login">Login</a>
</div>
</div>
"""
    return render_template_string(BASE_HTML, title="Register", body=body)


# login
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if not user or not check_password_hash(user.password, request.form["password"]):
            error = "Invalid email or password"
        else:
            login_user(user)
            return redirect("/dashboard")

    body = f"""
<div class="card p-4 shadow" style="max-width:400px;width:100%">
<div class="text-center">
<img src="/static/logo.jpg" class="logo">
</div>

<h4 class="text-center mb-3">Login</h4>
{f'<div class="alert alert-danger text-center">{error}</div>' if error else ''}

<form method="post">
<input class="form-control mb-3" name="email" placeholder="Email" required>
<input class="form-control mb-3" type="password" name="password" placeholder="Password" required>
<button class="btn btn-primary w-100">Login</button>
</form>

<div class="text-center mt-3">
<a href="/">Register</a> | <a href="/forgot">Forgot password?</a>
</div>
</div>
"""
    return render_template_string(BASE_HTML, title="Login", body=body)


# forgot password
@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    error = None

    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if not user:
            error = "Email not found"
        else:
            otp = random.randint(100000, 999999)
            session["otp"] = otp
            session["email"] = user.email
            send_email(user.email, "OTP Code", f"Your OTP is: {otp}")
            return redirect("/reset")

    body = f"""
<div class="card p-4 shadow" style="max-width:400px;width:100%">
<h5 class="text-center mb-3">Forgot Password</h5>
{f'<div class="alert alert-danger text-center">{error}</div>' if error else ''}
<form method="post">
<input class="form-control mb-3" name="email" placeholder="Registered Email" required>
<button class="btn btn-warning w-100">Send OTP</button>
</form>
</div>
"""
    return render_template_string(BASE_HTML, title="Forgot Password", body=body)


# reset password
@app.route("/reset", methods=["GET", "POST"])
def reset():
    error = None

    if request.method == "POST":
        if request.form["otp"] != str(session.get("otp")):
            error = "OTP is incorrect"
        elif request.form["password"] != request.form["confirm"]:
            error = "Passwords do not match"
        else:
            user = User.query.filter_by(email=session.get("email")).first()
            user.password = generate_password_hash(request.form["password"])
            db.session.commit()

            send_email(
                user.email,
                "Password Changed",
                f"Your password was changed on {datetime.now()}"
            )

            session.clear()
            return redirect("/login")

    body = f"""
<div class="card p-4 shadow" style="max-width:400px;width:100%">
<h5 class="text-center mb-3">Reset Password</h5>
{f'<div class="alert alert-danger text-center">{error}</div>' if error else ''}
<form method="post">
<input class="form-control mb-2" name="otp" placeholder="OTP" required>
<input class="form-control mb-2" type="password" name="password" placeholder="New Password" required>
<input class="form-control mb-3" type="password" name="confirm" placeholder="Confirm Password" required>
<button class="btn btn-success w-100">Update</button>
</form>
</div>
"""
    return render_template_string(BASE_HTML, title="Reset Password", body=body)


# dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    admin_btn = '<a href="/admin" class="btn btn-dark mt-3">Admin Dashboard</a>' if is_admin() else ''
    return f"""
<div class="text-center">
<h3>Welcome {current_user.first_name}</h3>
<p>Registration No: {current_user.reg_no}</p>
<p>Role: {current_user.role}</p>
{admin_btn}
<br>
<a href="/logout" class="btn btn-danger mt-3">Logout</a>
</div>
"""


# admin dashboard
@app.route("/admin")
@login_required
def admin():
    if not is_admin():
        return "Access Denied", 403

    users = User.query.all()

    body = f"""
<div class="card p-4 shadow" style="max-width:1000px;width:100%">
<h3 class="text-center mb-4">Admin Dashboard</h3>

<table class="table table-bordered table-striped">
<thead class="table-dark">
<tr>
<th>Reg No</th><th>Name</th><th>Email</th><th>Mobile</th><th>District</th><th>Role</th>
</tr>
</thead>
<tbody>
{''.join([f'''
<tr>
<td>{u.reg_no}</td>
<td>{u.first_name} {u.last_name}</td>
<td>{u.email}</td>
<td>{u.mobile}</td>
<td>{u.district}</td>
<td>{u.role}</td>
</tr>
''' for u in users])}
</tbody>
</table>

<div class="text-center">
<a href="/dashboard" class="btn btn-secondary">Back</a>
<a href="/logout" class="btn btn-danger">Logout</a>
</div>
</div>
"""
    return render_template_string(BASE_HTML, title="Admin Dashboard", body=body)


# logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
