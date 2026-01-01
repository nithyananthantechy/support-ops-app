from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from models.user import User
from models.attendance import Attendance
from extensions import db
import datetime

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash("Email address already registered.")
            return redirect(url_for("auth.register"))

        new_user = User(name=name, email=email)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)

            # Create a new attendance record
            attendance = Attendance(
                user_id=current_user.id,
                login_time=datetime.datetime.utcnow(),
                status="Logged In"
            )
            db.session.add(attendance)
            db.session.commit()

            return redirect(url_for("dashboard.home"))
        
        flash("Invalid credentials")

    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    # Find the latest attendance record for the current user
    attendance = Attendance.query.filter_by(
        user_id=current_user.id, 
        status="Logged In"
    ).order_by(Attendance.login_time.desc()).first()

    if attendance:
        attendance.logout_time = datetime.datetime.utcnow()
        attendance.status = "Logged Out"
        db.session.commit()

    logout_user()
    return redirect(url_for("auth.login"))
