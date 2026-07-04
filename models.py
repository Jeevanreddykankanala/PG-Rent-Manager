from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Hosteler(db.Model):
    __tablename__ = "hostelers"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    room_number = db.Column(db.String(20), nullable=False)

    mobile = db.Column(db.String(15), nullable=False)

    monthly_rent = db.Column(db.Float, nullable=False)

    joining_date = db.Column(db.Date, nullable=False)

    next_payment_date = db.Column(db.Date, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    payments = db.relationship(
        "Payment",
        backref="hosteler",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Hosteler {self.name}>"



class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)

    hosteler_id = db.Column(
        db.Integer,
        db.ForeignKey("hostelers.id"),
        nullable=False
    )

    payment_date = db.Column(
        db.Date,
        nullable=False
    )

    amount = db.Column(
        db.Float,
        nullable=False
    )

    months_paid = db.Column(
        db.Integer,
        default=1
    )

    remarks = db.Column(
        db.String(200)
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Payment {self.amount}>"