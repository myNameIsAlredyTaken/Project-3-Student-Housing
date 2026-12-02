"""
Mini Student Housing app: a tiny Flask project that shows the important ideas.

The big picture:
  browser asks for a URL  ->  Flask finds the matching route (a Python function)
  ->  the function decides what data to use  ->  a template turns that data into HTML
  ->  the HTML goes back to the browser.
"""
from flask import Flask, render_template, redirect, url_for, session
from mock_data import *
from helpers import *
from routes_login import login_bp
from routes_report_page import report_page_bp
from routes_reports import report_bp
from routes_student_tasks import student_tasks_bp

app = Flask(__name__)
app.register_blueprint(login_bp)
app.secret_key = "demo-only-change-me"  # signs the login cookie (use an environment variable in the real project)


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# ROUTES: one route = one URL. Most of them end with render_template(...)
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))  # access rule: you must be logged in
    return render_template("report.html", categories=CATEGORIES, error=None)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
