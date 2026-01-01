from extensions import db
from sqlalchemy import Integer, String, Date, Time, ForeignKey
from sqlalchemy.orm import relationship
import datetime

class Shift(db.Model):
    __tablename__ = "shifts"

    id = db.Column(Integer, primary_key=True)
    user_id = db.Column(Integer, ForeignKey("user.id"), nullable=False)
    shift_name = db.Column(String(50), nullable=False)  # Morning, Evening, Night
    start_time = db.Column(Time, nullable=False)
    end_time = db.Column(Time, nullable=False)
    date = db.Column(Date, default=datetime.date.today)

    user = relationship("User", back_populates="shifts")

    def __repr__(self):
        return f"<Shift {self.id} - {self.user.name} ({self.shift_name})>"
