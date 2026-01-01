from extensions import db
from sqlalchemy import Integer, String, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
import datetime

class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(Integer, primary_key=True)
    user_id = db.Column(Integer, ForeignKey("user.id"), nullable=False)
    login_time = db.Column(DateTime, default=datetime.datetime.utcnow)
    logout_time = db.Column(DateTime, nullable=True)
    date = db.Column(Date, default=datetime.date.today)
    status = db.Column(String(20), default="Logged In")

    user = relationship("User", back_populates="attendance_records")

    def __repr__(self):
        return f"<Attendance {self.id} - {self.user.name}>"
