from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models.user import User
from models.attendance import Attendance
from models.shift import Shift
from extensions import db
from sqlalchemy import func
import datetime

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def home():
    today = datetime.date.today()

    # Subquery to find the latest login time for each user today
    latest_attendance_sq = db.session.query(
        Attendance.user_id,
        func.max(Attendance.login_time).label("max_login_time")
    ).filter(func.date(Attendance.login_time) == today).group_by(Attendance.user_id).subquery()

    # Join User with their current shift and latest attendance status
    team_status = db.session.query(
        User.name,
        Shift.shift_name,
        Attendance.status,
        Attendance.login_time
    ).select_from(User).outerjoin(
        Shift, (User.id == Shift.user_id) & (Shift.date == today)
    ).outerjoin(
        latest_attendance_sq, User.id == latest_attendance_sq.c.user_id
    ).outerjoin(
        Attendance, (Attendance.user_id == latest_attendance_sq.c.user_id) & (Attendance.login_time == latest_attendance_sq.c.max_login_time)
    ).order_by(User.name).all()

    return render_template("dashboard.html", user=current_user, team_status=team_status)
