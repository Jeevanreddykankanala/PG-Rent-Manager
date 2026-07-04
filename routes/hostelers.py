from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from models import db, Hosteler
from utils import calculate_status


hostelers_bp = Blueprint(
    "hostelers",
    __name__
)


# ==========================================
# Add Hosteler
# ==========================================

@hostelers_bp.route("/add", methods=["GET", "POST"])
def add_hosteler():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        room_number = request.form.get(
            "room_number",
            ""
        ).strip()

        mobile = request.form.get(
            "mobile",
            ""
        ).strip()

        monthly_rent = request.form.get(
            "monthly_rent",
            ""
        ).strip()

        joining_date = request.form.get(
            "joining_date",
            ""
        ).strip()

        next_payment_date = request.form.get(
            "next_payment_date",
            ""
        ).strip()

        # -----------------------------
        # Validation
        # -----------------------------

        if name == "":
            flash("Name is required.", "danger")
            return render_template(
                "add_hosteler.html"
            )

        if room_number == "":
            flash("Room Number is required.", "danger")
            return render_template(
                "add_hosteler.html"
            )

        if mobile == "":
            flash("Mobile Number is required.", "danger")
            return render_template(
                "add_hosteler.html"
            )

        if len(mobile) != 10:
            flash(
                "Mobile number must contain 10 digits.",
                "danger"
            )
            return render_template(
                "add_hosteler.html"
            )

        
        try:

            monthly_rent = float(monthly_rent)

            joining_date = datetime.strptime(
                joining_date,
                "%Y-%m-%d"
            ).date()

            next_payment_date = datetime.strptime(
                next_payment_date,
                "%Y-%m-%d"
            ).date()

        except Exception:

            flash(
                "Invalid form data.",
                "danger"
            )

            return render_template(
                "add_hosteler.html"
            )

        new_hosteler = Hosteler(

            name=name,

            room_number=room_number,

            mobile=mobile,

            monthly_rent=monthly_rent,

            joining_date=joining_date,

            next_payment_date=next_payment_date

        )

        db.session.add(
            new_hosteler
        )

        db.session.commit()

        flash(
            "Hosteler added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "dashboard.dashboard"
            )
        )

    return render_template(
        "add_hosteler.html"
    )


# ==========================================
# Hosteler Details
# ==========================================

@hostelers_bp.route(
    "/hosteler/<int:hosteler_id>"
)
def hosteler_details(
    hosteler_id
):

    hosteler = Hosteler.query.get_or_404(
        hosteler_id
    )

    payments = sorted(
        hosteler.payments,
        key=lambda x: x.payment_date,
        reverse=True
    )

    days_left, status = calculate_status(
        hosteler.next_payment_date
    )

    total_paid = 0

    for payment in payments:

        total_paid += payment.amount

    return render_template(
        "details.html",
        hosteler=hosteler,
        payments=payments,
        days_left=days_left,
        status=status,
        total_paid=total_paid
    )



# ==========================================
# Edit Hosteler
# ==========================================

@hostelers_bp.route(
    "/edit/<int:hosteler_id>",
    methods=["GET", "POST"]
)
def edit_hosteler(hosteler_id):

    hosteler = Hosteler.query.get_or_404(hosteler_id)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        room_number = request.form.get("room_number", "").strip()
        mobile = request.form.get("mobile", "").strip()
        monthly_rent = request.form.get("monthly_rent", "").strip()
        joining_date = request.form.get("joining_date", "").strip()
        next_payment_date = request.form.get(
            "next_payment_date",
            ""
        ).strip()

        if not name:
            flash("Name cannot be empty.", "danger")
            return redirect(
                url_for(
                    "hostelers.edit_hosteler",
                    hosteler_id=hosteler.id
                )
            )

        if len(mobile) != 10:
            flash(
                "Enter a valid mobile number.",
                "danger"
            )
            return redirect(
                url_for(
                    "hostelers.edit_hosteler",
                    hosteler_id=hosteler.id
                )
            )

        room_exists = Hosteler.query.filter(
            Hosteler.room_number == room_number,
            Hosteler.id != hosteler.id
        ).first()

        if room_exists:

            flash(
                "Another hosteler is already in this room.",
                "warning"
            )

            return redirect(
                url_for(
                    "hostelers.edit_hosteler",
                    hosteler_id=hosteler.id
                )
            )

        try:

            hosteler.name = name

            hosteler.room_number = room_number

            hosteler.mobile = mobile

            hosteler.monthly_rent = float(
                monthly_rent
            )

            hosteler.joining_date = datetime.strptime(
                joining_date,
                "%Y-%m-%d"
            ).date()

            hosteler.next_payment_date = datetime.strptime(
                next_payment_date,
                "%Y-%m-%d"
            ).date()

            db.session.commit()

            flash(
                "Hosteler updated successfully.",
                "success"
            )

            return redirect(
                url_for(
                    "hostelers.hosteler_details",
                    hosteler_id=hosteler.id
                )
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to update hosteler.",
                "danger"
            )

    return render_template(
        "edit_hosteler.html",
        hosteler=hosteler
    )


# ==========================================
# Delete Hosteler
# ==========================================

@hostelers_bp.route(
    "/delete/<int:hosteler_id>",
    methods=["POST"]
)
def delete_hosteler(hosteler_id):

    hosteler = Hosteler.query.get_or_404(
        hosteler_id
    )

    try:

        db.session.delete(hosteler)

        db.session.commit()

        flash(
            "Hosteler deleted successfully.",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to delete hosteler.",
            "danger"
        )

    return redirect(
        url_for(
            "dashboard.dashboard"
        )
    )


# ==========================================
# Search Hostelers
# ==========================================

@hostelers_bp.route("/search")
def search_hostelers():

    keyword = request.args.get("q", "").strip()

    if keyword == "":
        return redirect(
            url_for("dashboard.dashboard")
        )

    hostelers = Hosteler.query.filter(

        (Hosteler.name.ilike(f"%{keyword}%")) |

        (Hosteler.room_number.ilike(f"%{keyword}%")) |

        (Hosteler.mobile.ilike(f"%{keyword}%"))

    ).all()

    for hosteler in hostelers:

        days_left, status = calculate_status(
            hosteler.next_payment_date
        )

        hosteler.days_left = days_left
        hosteler.status = status

    hostelers.sort(key=lambda x: x.days_left)

    return render_template(
        "dashboard.html",
        hostelers=hostelers,
        search=keyword,
        total_hostelers=len(hostelers),
        total_monthly_collection=sum(
            h.monthly_rent for h in hostelers
        ),
        due_today=sum(
            1 for h in hostelers if h.status == "Today"
        ),
        overdue=sum(
            1 for h in hostelers if h.status == "Overdue"
        ),
        upcoming=sum(
            1 for h in hostelers
            if h.status in ("Due Soon", "Upcoming")
        )
    )


# ==========================================
# Hosteler Statistics
# ==========================================

@hostelers_bp.route("/statistics")
def hosteler_statistics():

    hostelers = Hosteler.query.all()

    total_hostelers = len(hostelers)

    total_monthly_income = sum(
        h.monthly_rent for h in hostelers
    )

    total_received = 0

    total_pending = 0

    for hosteler in hostelers:

        paid = sum(
            payment.amount
            for payment in hosteler.payments
        )

        total_received += paid

        if hosteler.payments:

            days_left, status = calculate_status(
                hosteler.next_payment_date
            )

            if status in ["Overdue", "Today"]:
                total_pending += hosteler.monthly_rent

    return {

        "total_hostelers": total_hostelers,

        "monthly_income": total_monthly_income,

        "received_amount": total_received,

        "pending_amount": total_pending

    }


# ==========================================
# Quick Dashboard Refresh
# ==========================================

@hostelers_bp.route("/refresh")
def refresh_dashboard():

    return redirect(
        url_for("dashboard.dashboard")
    )