
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, timedelta

import csv
import io
from flask import make_response


# Create Flask application
app = Flask(__name__)
app.secret_key = "my-secret-key"

# Configure database
import os

database_url = os.environ.get(
    "DATABASE_URL",
    "sqlite:///tasks.db"
)

if database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

app.config['SQLALCHEMY_DATABASE_URI'] = database_url

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db = SQLAlchemy(app)
from flask_migrate import Migrate

migrate = Migrate(app, db)


# Create Task model
class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500))
    priority = db.Column(db.String(20), default="Medium")
    category = db.Column(db.String(50), default="General")
    status = db.Column(db.String(20), default="Pending")
    due_date = db.Column(db.Date)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class TaskActivity(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    task_id = db.Column(db.Integer, nullable=True)

    task_title = db.Column(db.String(200))

    action = db.Column(db.String(50))
    details = db.Column(db.String(500))

    activity_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# Create database tables
# with app.app_context():
#     db.create_all()

# Display all tasks, with search

# Display all tasks, with search, filters and sorting
@app.route("/")
def home():

    search = request.args.get("search", "")
    status = request.args.get("status", "All")
    priority = request.args.get("priority", "All")
    category = request.args.get("category", "All")
    task_filter = request.args.get("task_filter", "All")
    sort_by = request.args.get("sort_by", "All")

    query = Task.query

    # Search tasks by title
    if search:
        query = query.filter(Task.title.contains(search))

    # Filter tasks by status
    if status == "Pending":
        query = query.filter_by(status="Pending")

    elif status == "Completed":
        query = query.filter_by(status="Completed")
    elif status == "In Progress":
        query = query.filter_by(status="In Progress")

    # Filter tasks by priority
    if priority != "All":
        query = query.filter_by(priority=priority)
    if category != "All":
        query = query.filter_by(category=category)

    tasks = query.all()

    today = date.today()

    # Calculate overdue tasks
    overdue_tasks = [
        task for task in tasks
        if task.due_date
        and task.due_date < today
        and task.status == "Pending"
    ]

    # Apply overdue filter
    if task_filter == "Overdue":
        tasks = [
            task for task in tasks
            if task.due_date
            and task.due_date < today
            and task.status == "Pending"
        ]

    # Sort tasks by due date

    if sort_by == "Ascending":

        tasks = sorted(
            tasks,
            key=lambda task: (
                task.due_date is None,
                task.due_date or date.max
            )
        )

    elif sort_by == "Descending":

        tasks_with_dates = [
            task for task in tasks if task.due_date
        ]

        tasks_without_dates = [
            task for task in tasks if not task.due_date
        ]

        tasks = (
            sorted(
                tasks_with_dates,
                key=lambda task: task.due_date,
                reverse=True
            )
            + tasks_without_dates
        )

    elif sort_by == "PriorityHigh":

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        tasks = sorted(
            tasks,
            key=lambda task: priority_order.get(task.priority, 4)
        )

    elif sort_by == "PriorityLow":

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        tasks = sorted(
            tasks,
            key=lambda task: priority_order.get(task.priority, 4),
            reverse=True
        )


   
    # Dashboard counts
    total_tasks = Task.query.count()

    pending_tasks = Task.query.filter_by(
        status="Pending"
    ).count()

    completed_tasks = Task.query.filter_by(
        status="Completed"
    ).count()

    in_progress_tasks = Task.query.filter_by(
        status="In Progress"
    ).count()

    # Pagination
    page = request.args.get("page", 1, type=int)

    per_page = 5

    total_task_count = len(tasks)

    start = (page - 1) * per_page
    end = start + per_page

    paginated_tasks = tasks[start:end]

    total_pages = (total_task_count + per_page - 1) // per_page

    return render_template(
        "index.html",
        tasks=paginated_tasks,
        page=page,
        total_pages=total_pages,
        search=search,
        status=status,
        total_tasks=total_tasks,
        pending_tasks=pending_tasks,
        completed_tasks=completed_tasks,
        priority=priority,
        overdue_tasks=overdue_tasks,
        task_filter=task_filter,
        sort_by=sort_by,
        category=category,
        in_progress_tasks=in_progress_tasks
    )


@app.route("/export-csv")
def export_csv():

    tasks = Task.query.all()

    output = io.StringIO()

    writer = csv.writer(output)

    # CSV column headings
    writer.writerow([
        "ID",
        "Title",
        "Description",
        "Priority",
        "Category",
        "Status",
        "Due Date",
        "Created Date",
        "Updated Date"
    ])

    # Write task records
    for task in tasks:
        writer.writerow([
            task.id,
            task.title,
            task.description,
            task.priority,
            task.category,
            task.status,
            task.due_date,
            task.created_date,
            task.updated_date
        ])

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = "attachment; filename=tasks.csv"
    response.headers["Content-Type"] = "text/csv"

    return response


@app.route("/import-csv", methods=["GET", "POST"])
def import_csv():

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please select a CSV file.")
            return redirect(url_for("home"))

        try:
            stream = io.StringIO(
                file.stream.read().decode("utf-8-sig"),
                newline=None
            )

            reader = csv.DictReader(stream)

            required_columns = {
                "Title", "Description", "Priority",
                "Category", "Status", "Due Date"
            }

            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                flash("Invalid CSV format. Please use the exported CSV file.")
                return redirect(url_for("home"))

            imported_count = 0

            for row in reader:

                title = (row.get("Title") or "").strip()

                if not title:
                    continue

                due_date_text = (row.get("Due Date") or "").strip()

                due_date = (
                    datetime.strptime(due_date_text, "%Y-%m-%d").date()
                    if due_date_text else None
                )

                task = Task(
                    title=title,
                    description=row.get("Description", ""),
                    priority=row.get("Priority", "Medium"),
                    category=row.get("Category", "General"),
                    status=row.get("Status", "Pending"),
                    due_date=due_date
                )

                db.session.add(task)
                imported_count += 1

            db.session.commit()
            

            flash(f"{imported_count} tasks imported successfully!")

        except (UnicodeDecodeError, csv.Error, ValueError):
            db.session.rollback()
            flash("Unable to import CSV. Please check the file format.")

        except Exception:
            db.session.rollback()
            flash("Import failed. Please check your CSV file.")

        return redirect(url_for("home"))

    return redirect(url_for("home"))


# Add new task
@app.route("/add", methods=["POST"])
def add_task():

    title = request.form.get("title")
    description = request.form.get("description")
    priority = request.form.get("priority")
    category = request.form.get("category")
    due_date = request.form.get("due_date")

    new_task = Task(
    title=title,
    description=description,
    priority=priority,
    category=category,
    status="Pending",
    due_date=datetime.strptime(due_date, "%Y-%m-%d").date() if due_date else None
)

    db.session.add(new_task)

    db.session.commit()

    activity = TaskActivity(
        task_id=new_task.id,
        action="Created",
        details="New task was created"
    )
    db.session.add(activity)
    db.session.commit()



    
    flash("Task added successfully!", "success")

    return redirect(url_for("home"))

# Edit existing task
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    task = Task.query.get_or_404(task_id)

    if request.method == "POST":

        task.title = request.form.get("title")
        task.description = request.form.get("description")
        task.priority = request.form.get("priority")
        task.category = request.form.get("category")
        task.status = request.form.get("status")
        due_date = request.form.get("due_date")
        task.due_date = datetime.strptime(due_date, "%Y-%m-%d").date() if due_date else None

        db.session.commit()
        activity = TaskActivity(
          task_id=task.id,
          action="Updated",
          details="Task details were updated"
)

        db.session.add(activity)
        db.session.commit()
        flash("Task edited successfully!", "success")

        return redirect(url_for("home"))

    return render_template("edit.html", task=task)


# Delete existing task
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    task = Task.query.get_or_404(task_id)

    db.session.delete(task)

    db.session.commit()
    activity = TaskActivity(
      task_id=task.id,
      action="Deleted",
      details="Task was deleted"
      )

    db.session.add(activity)
    db.session.commit()



    flash("Task deleted successfully!", "success")
    return redirect(url_for("home"))

@app.route("/activity")
def activity_history():

    activities = TaskActivity.query.order_by(
        TaskActivity.activity_date.desc()
    ).all()

    return render_template(
        "activity.html",
        activities=activities
    )

@app.route("/reminders")
def reminders():

    today = date.today()

    upcoming_date = today + timedelta(days=3)

    reminder_tasks = Task.query.filter(
        Task.status != "Completed",
        Task.due_date <= upcoming_date
    ).order_by(Task.due_date.asc()).all()

    return render_template(
        "reminders.html",
        reminder_tasks=reminder_tasks,
        today=today
    )

@app.route("/reports")
def reports():

    total_tasks = Task.query.count()

    completed_tasks = Task.query.filter_by(
        status="Completed"
    ).count()

    pending_tasks = Task.query.filter_by(
        status="Pending"
    ).count()

    high_priority = Task.query.filter_by(
        priority="High"
    ).count()

    medium_priority = Task.query.filter_by(
        priority="Medium"
    ).count()

    low_priority = Task.query.filter_by(
        priority="Low"
    ).count()

    return render_template(
        "reports.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        high_priority=high_priority,
        medium_priority=medium_priority,
        low_priority=low_priority
    )
# Mark task as completed
@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):

    task = Task.query.get_or_404(task_id)

    task.status = "Completed"

    db.session.commit()

    activity = TaskActivity(
     task_id=task.id,
     action="Completed",
     details="Task was marked as completed"
     )

    db.session.add(activity)
    db.session.commit()



    flash("Task marked as completed!", "success")
    return redirect(url_for("home"))


# Run application
if __name__ == "__main__":
    app.run(debug=True)
