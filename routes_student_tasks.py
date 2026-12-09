from flask import Blueprint, render_template

student_tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")

@student_tasks_bp.route("/login", methods=["GET", "POST"])
def login():
    return render_template("login.html")  # GET (or failed POST): show the form

@student_tasks_bp.route("/")
def my_tasks():
    return render_template("my_tasks.html")