import os

from flask import Flask, redirect, session, url_for

from helpers import current_user
from routes_login import login_bp
from routes_maintenance_inbox import maintenance_inbox_bp
from routes_report_page import report_page_bp
from routes_student_tasks import student_tasks_bp


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("Missing required Flask environment variable: FLASK_SECRET_KEY")

app.register_blueprint(login_bp)
app.register_blueprint(maintenance_inbox_bp)
app.register_blueprint(report_page_bp)
app.register_blueprint(student_tasks_bp)


@app.context_processor
def inject_user():
    return {"user": current_user()}


@app.route("/")
def index():
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    if user["role_name"].lower() == "staff":
        return redirect(url_for("maintenance_inbox.inbox"))
    return redirect(url_for("report.report"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login.login"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
