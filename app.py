from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from datetime import datetime
from models import db, User, Task

app = Flask(__name__)

app.config["SECRET_KEY"] = "secret123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
@login_required
def index():
    tasks = Task.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template(
        "index.html",
        tasks=tasks
    )


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User(
            username=username,
            password=generate_password_hash(password)
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(
            username=username
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):
            login_user(user)
            return redirect("/")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")


@app.route("/add", methods=["GET", "POST"])
@login_required
def add():

    if request.method == "POST":

        title = request.form["title"]
        deadline = request.form["deadline"]

        task = Task(
            title=title,
            deadline=datetime.strptime(
                deadline,
                "%Y-%m-%d"
            ).date(),
            user_id=current_user.id
        )

        db.session.add(task)
        db.session.commit()

        return redirect("/")

    return render_template("add.html")


@app.route("/complete/<int:id>")
@login_required
def complete(id):

    task = Task.query.get_or_404(id)

    task.completed = not task.completed

    db.session.commit()

    return redirect("/")


@app.route("/delete/<int:id>")
@login_required
def delete(id):

    task = Task.query.get_or_404(id)

    db.session.delete(task)

    db.session.commit()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit(id):

    task = Task.query.get_or_404(id)

    if request.method == "POST":
        task.title = request.form["title"]

        task.deadline = datetime.strptime(
            request.form["deadline"],
            "%Y-%m-%d"
        ).date()

        db.session.commit()

        return redirect("/")

    return render_template(
        "edit.html",
        task=task
    )


if __name__ == "__main__":
    app.run(debug=True)