from flask import Blueprint, render_template, request
from models import Hosteler
from utils import calculate_status

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def dashboard():

    search = request.args.get("search", "").strip()

    if search:
        hostelers = Hosteler.query.filter(
            (Hosteler.name.ilike(f"%{search}%")) |
            (Hosteler.room_number.ilike(f"%{search}%")) |
            (Hosteler.mobile.ilike(f"%{search}%"))
        ).all()
    else:
        hostelers = Hosteler.query.all()

    total_hostelers = len(hostelers)

    total_monthly_collection = 0

    due_today = 0

    overdue = 0

    upcoming = 0

    for hosteler in hostelers:

        days_left, status = calculate_status(
            hosteler.next_payment_date
        )

        hosteler.days_left = days_left
        hosteler.status = status

        total_monthly_collection += hosteler.monthly_rent

        if status == "Today":
            due_today += 1

        elif status == "Overdue":
            overdue += 1

        else:
            upcoming += 1

    hostelers.sort(key=lambda x: x.days_left)

    return render_template(
        "dashboard.html",
        hostelers=hostelers,
        total_hostelers=total_hostelers,
        total_monthly_collection=total_monthly_collection,
        due_today=due_today,
        overdue=overdue,
        upcoming=upcoming,
        search=search
    )