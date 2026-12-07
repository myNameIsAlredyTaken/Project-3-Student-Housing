from flask import Blueprint, render_template, request
from werkzeug.security import check_password_hash, generate_password_hash

login_bp = Blueprint("login", __name__)

TEST_EMAIL = "student@example.com"
TEST_PASSWORD_HASH = generate_password_hash("123")

@login_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method != "POST":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        return "Email and password are required.", 400

    if email == TEST_EMAIL and check_password_hash(TEST_PASSWORD_HASH, password):
        return "Credentials matched."

    return "Invalid email or password.", 400