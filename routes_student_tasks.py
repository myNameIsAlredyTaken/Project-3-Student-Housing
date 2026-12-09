from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from db_connector import get_db_connection
from helpers import current_user


student_tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")

@student_tasks_bp.route("/")
def my_tasks():
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    if user["role_name"].lower() != "student":
        abort(403)

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT task_id, title, due_date, status
            FROM `TASK`
            WHERE assigned_user_id = %s
            ORDER BY due_date, task_id
            """,
            (user["user_id"],),
        )
        tasks = cursor.fetchall()
    finally:
        cursor.close()
        connection.close()

    completed_count = sum(task["status"] == "done" for task in tasks)
    remaining_count = len(tasks) - completed_count
    return render_template(
        "my_tasks.html",
        tasks=tasks,
        completed_count=completed_count,
        remaining_count=remaining_count,
        progress_percent=round(completed_count / len(tasks) * 100) if tasks else 0,
        today=date.today(),
        current_year=date.today().year,
    )


@student_tasks_bp.route("/<int:task_id>/status", methods=["POST"])
def update_task_status(task_id):
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    if user["role_name"].lower() != "student":
        abort(403)

    status = request.form.get("status")
    if status not in {"to_do", "done"}:
        abort(400, "Invalid task status.")

    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT task_id FROM `TASK` WHERE task_id = %s AND assigned_user_id = %s",
            (task_id, user["user_id"]),
        )
        if cursor.fetchone() is None:
            abort(404)

        cursor.execute(
            """
            UPDATE `TASK`
            SET status = %s
            WHERE task_id = %s AND assigned_user_id = %s
            """,
            (status, task_id, user["user_id"]),
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()

    flash("Task status updated.")
    return redirect(url_for("tasks.my_tasks"))