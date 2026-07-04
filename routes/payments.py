from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from models import db, Hosteler, Payment
from utils import (
    calculate_status,
    calculate_next_due
)

payments_bp = Blueprint(
    "payments",
    __name__
)


# ==========================================================
# Mark Rent as Paid
# ==========================================================

@payments_bp.route(
    "/pay/<int:hosteler_id>",
    methods=["GET", "POST"]
)
def mark_paid(hosteler_id):

    hosteler = Hosteler.query.get_or_404(hosteler_id)

    if request.method == "POST":

        amount = request.form.get("amount")
        months_paid = request.form.get("months_paid")
        remarks = request.form.get("remarks")

        if amount == "":

            flash(
                "Amount is required.",
                "danger"
            )

            return redirect(
                url_for(
                    "payments.mark_paid",
                    hosteler_id=hosteler.id
                )
            )

        try:

            amount = float(amount)

            months_paid = int(months_paid)

        except:

            flash(
                "Invalid data.",
                "danger"
            )

            return redirect(
                url_for(
                    "payments.mark_paid",
                    hosteler_id=hosteler.id
                )
            )

        payment = Payment(

            hosteler_id=hosteler.id,

            payment_date=date.today(),

            amount=amount,

            months_paid=months_paid,

            remarks=remarks

        )

        db.session.add(payment)

        hosteler.next_payment_date = calculate_next_due(

            hosteler.next_payment_date,

            months_paid

        )

        db.session.commit()

        flash(

            "Payment Added Successfully.",

            "success"

        )

        return redirect(

            url_for(

                "hostelers.hosteler_details",

                hosteler_id=hosteler.id

            )

        )

    days_left, status = calculate_status(

        hosteler.next_payment_date

    )

    return render_template(

        "payment.html",

        hosteler=hosteler,

        days_left=days_left,

        status=status

    )


# ==========================================================
# Advance Payment
# ==========================================================

@payments_bp.route(
    "/advance/<int:hosteler_id>",
    methods=["GET", "POST"]
)
def advance_payment(hosteler_id):

    hosteler = Hosteler.query.get_or_404(hosteler_id)

    if request.method == "POST":

        amount = request.form.get("amount", "").strip()
        months_paid = request.form.get("months_paid", "").strip()
        remarks = request.form.get("remarks", "").strip()

        if amount == "" or months_paid == "":

            flash(
                "Please fill all required fields.",
                "danger"
            )

            return redirect(
                url_for(
                    "payments.advance_payment",
                    hosteler_id=hosteler.id
                )
            )

        try:

            amount = float(amount)
            months_paid = int(months_paid)

        except ValueError:

            flash(
                "Invalid amount or months.",
                "danger"
            )

            return redirect(
                url_for(
                    "payments.advance_payment",
                    hosteler_id=hosteler.id
                )
            )

        payment = Payment(

            hosteler_id=hosteler.id,

            payment_date=date.today(),

            amount=amount,

            months_paid=months_paid,

            remarks=remarks if remarks else "Advance Payment"

        )

        db.session.add(payment)

        hosteler.next_payment_date = calculate_next_due(
            hosteler.next_payment_date,
            months_paid
        )

        db.session.commit()

        flash(
            "Advance payment added successfully.",
            "success"
        )

        return redirect(
            url_for(
                "hostelers.hosteler_details",
                hosteler_id=hosteler.id
            )
        )

    return render_template(
        "payment.html",
        hosteler=hosteler,
        advance=True
    )


# ==========================================================
# Payment History
# ==========================================================

@payments_bp.route("/payments/<int:hosteler_id>")
def payment_history(hosteler_id):

    hosteler = Hosteler.query.get_or_404(hosteler_id)

    payments = Payment.query.filter_by(
        hosteler_id=hosteler.id
    ).order_by(
        Payment.payment_date.desc()
    ).all()

    total_paid = sum(
        payment.amount for payment in payments
    )

    return render_template(

        "payment_history.html",

        hosteler=hosteler,

        payments=payments,

        total_paid=total_paid

    )


# ==========================================================
# Edit Payment
# ==========================================================

@payments_bp.route(
    "/payment/edit/<int:payment_id>",
    methods=["GET", "POST"]
)
def edit_payment(payment_id):

    payment = Payment.query.get_or_404(payment_id)

    hosteler = Hosteler.query.get_or_404(
        payment.hosteler_id
    )

    if request.method == "POST":

        amount = request.form.get(
            "amount",
            ""
        ).strip()

        months_paid = request.form.get(
            "months_paid",
            ""
        ).strip()

        remarks = request.form.get(
            "remarks",
            ""
        ).strip()

        payment_date = request.form.get(
            "payment_date",
            ""
        ).strip()

        if amount == "" or months_paid == "" or payment_date == "":

            flash(
                "All required fields must be filled.",
                "danger"
            )

            return redirect(
                url_for(
                    "payments.edit_payment",
                    payment_id=payment.id
                )
            )

        try:

            payment.amount = float(amount)

            payment.months_paid = int(months_paid)

            payment.payment_date = datetime.strptime(
                payment_date,
                "%Y-%m-%d"
            ).date()

            payment.remarks = remarks

            db.session.commit()

            flash(
                "Payment updated successfully.",
                "success"
            )

            return redirect(
                url_for(
                    "payments.payment_history",
                    hosteler_id=hosteler.id
                )
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to update payment.",
                "danger"
            )

    return render_template(
        "edit_payment.html",
        payment=payment,
        hosteler=hosteler
    )


# ==========================================================
# Delete Payment
# ==========================================================

@payments_bp.route(
    "/payment/delete/<int:payment_id>",
    methods=["POST"]
)
def delete_payment(payment_id):

    payment = Payment.query.get_or_404(
        payment_id
    )

    hosteler = Hosteler.query.get_or_404(
        payment.hosteler_id
    )

    try:

        # Restore due date before deleting payment
        hosteler.next_payment_date = (
            hosteler.next_payment_date -
            relativedelta(months=payment.months_paid)
        )

        db.session.delete(payment)

        db.session.commit()

        flash(
            "Payment deleted successfully.",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to delete payment.",
            "danger"
        )

    return redirect(
        url_for(
            "payments.payment_history",
            hosteler_id=hosteler.id
        )
    )


