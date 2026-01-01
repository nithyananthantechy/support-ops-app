from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import User
from models.shift import Shift
from extensions import db
import datetime

roster_bp = Blueprint("roster", __name__)

@roster_bp.route("/", methods=["GET", "POST"])
@login_required
def roster():
    if request.method == "POST":
        user_id = request.form.get("user_id")
        shift_name = request.form.get("shift_name")
        start_time_str = request.form.get("start_time")
        end_time_str = request.form.get("end_time")
        date_str = request.form.get("date")

        start_time = datetime.datetime.strptime(start_time_str, "%H:%M").time()
        end_time = datetime.datetime.strptime(end_time_str, "%H:%M").time()
        date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()

        # Check if a shift already exists for this user on this date
        existing_shift = Shift.query.filter_by(user_id=user_id, date=date).first()
        if existing_shift:
            flash("A shift is already assigned to this user for the selected date.", "warning")
        else:
            new_shift = Shift(
                user_id=user_id,
                shift_name=shift_name,
                start_time=start_time,
                end_time=end_time,
                date=date
            )
            db.session.add(new_shift)
            db.session.commit()
            flash("Shift assigned successfully!", "success")

        return redirect(url_for("roster.roster"))

    users = User.query.all()
    shifts = Shift.query.order_by(Shift.date.desc()).all()
    return render_template("roster.html", users=users, shifts=shifts, user=current_user)
