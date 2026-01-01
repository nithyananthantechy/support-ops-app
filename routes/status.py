from flask import Blueprint, render_template
from flask_login import login_required
from models.user import User
from models.shift import Shift
from models.attendance import Attendance
from extensions import db
import datetime

status_bp = Blueprint("status", __name__, url_prefix="/status")

@status_bp.route("/shift")
@login_required
def shift_status():
    today = datetime.date.today()
    now = datetime.datetime.now().time()

    users = User.query.all()
    shift_data = []

    for user in users:
        # Get today's shift for the user
        shift = Shift.query.filter_by(user_id=user.id, date=today).first()

        # Get latest attendance record for today
        latest_attendance = Attendance.query.filter(
            Attendance.user_id == user.id,
            db.func.date(Attendance.login_time) == today
        ).order_by(Attendance.login_time.desc()).first()

        login_status = "Offline"
        if latest_attendance:
            login_status = latest_attendance.status

        current_shift_status = "Not Scheduled"
        shift_name = "N/A"
        shift_start = "N/A"
        shift_end = "N/A"

        if shift:
            shift_name = shift.shift_name
            shift_start = shift.start_time
            shift_end = shift.end_time

            if now < shift.start_time:
                current_shift_status = "Upcoming"
            elif shift.start_time <= now <= shift.end_time:
                if login_status == "Logged In":
                    current_shift_status = "On Duty"
                else:
                    current_shift_status = "Absent"
            elif now > shift.end_time:
                current_shift_status = "Completed"
        
        shift_data.append({
            "user_name": user.name,
            "shift_name": shift_name,
            "shift_start": shift_start,
            "shift_end": shift_end,
            "login_status": login_status,
            "current_shift_status": current_shift_status
        })

    return render_template("status/shift_status.html", shift_data=shift_data)

@status_bp.route("/quality")
@login_required
def quality_status():
    today = datetime.date.today()

    users = User.query.all()
    quality_data = []

    for user in users:
        shift = Shift.query.filter_by(user_id=user.id, date=today).first()
        # Get the latest attendance record for today that has a login_time
        latest_attendance = Attendance.query.filter(
            Attendance.user_id == user.id,
            db.func.date(Attendance.login_time) == today,
            Attendance.login_time.isnot(None)
        ).order_by(Attendance.login_time.desc()).first()

        # Initialize metrics
        on_time_login_status = "N/A"
        shift_adherence_status = "N/A"
        attendance_completeness_status = "N/A"
        quality_score = 0
        shift_name_display = "N/A"

        if shift:
            shift_name_display = shift.shift_name
            # --- On-Time Login ---
            if latest_attendance:
                if latest_attendance.login_time.time() <= shift.start_time:
                    on_time_login_status = "On Time"
                else:
                    on_time_login_status = "Late"
            else:
                on_time_login_status = "No Login"

            # --- Shift Adherence ---
            if latest_attendance:
                # Check for full adherence: login on time AND logout on time
                if (latest_attendance.login_time.time() <= shift.start_time and
                    latest_attendance.logout_time and latest_attendance.logout_time.time() >= shift.end_time):
                    shift_adherence_status = "Adhered"
                else:
                    shift_adherence_status = "Partial"
            else:
                shift_adherence_status = "Not Adhered"

            # --- Attendance Completeness ---
            if latest_attendance:
                if latest_attendance.logout_time:
                    attendance_completeness_status = "Complete"
                else:
                    attendance_completeness_status = "Missing Logout"
            else:
                attendance_completeness_status = "Missing Attendance"
        else:
            # No shift assigned for today, so metrics are not applicable
            on_time_login_status = "Not Scheduled"
            shift_adherence_status = "Not Scheduled"
            attendance_completeness_status = "Not Scheduled"

        # --- Quality Score Calculation ---
        if on_time_login_status == "On Time":
            quality_score += 1
        if shift_adherence_status == "Adhered":
            quality_score += 1
        if attendance_completeness_status == "Complete":
            quality_score += 1

        quality_data.append({
            "user_name": user.name,
            "shift_name": shift_name_display,
            "on_time_login": on_time_login_status,
            "shift_adherence": shift_adherence_status,
            "attendance_completeness": attendance_completeness_status,
            "quality_score": quality_score
        })

    return render_template("status/quality_status.html", quality_data=quality_data)

@status_bp.route("/compliance")
@login_required
def compliance_status():
    return render_template("status/compliance_status.html")
