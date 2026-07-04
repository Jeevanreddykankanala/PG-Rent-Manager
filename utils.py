from datetime import date
from dateutil.relativedelta import relativedelta


def calculate_status(next_payment_date):
    """
    Returns:
        days_left
        payment_status
    """

    today = date.today()

    days_left = (next_payment_date - today).days

    if days_left < 0:
        status = "Overdue"

    elif days_left == 0:
        status = "Today"

    elif days_left <= 3:
        status = "Due Soon"

    else:
        status = "Upcoming"

    return days_left, status


def calculate_next_due(current_due_date, months_paid):
    """
    Advance next due date by given number of months.
    """

    return current_due_date + relativedelta(months=months_paid)


def dashboard_priority(hosteler):
    """
    Used for sorting dashboard.
    """

    days_left, status = calculate_status(
        hosteler.next_payment_date
    )

    return days_left


def payment_summary(hosteler):
    """
    Returns total paid amount.
    """

    total = 0

    for payment in hosteler.payments:
        total += payment.amount

    return total


def payment_count(hosteler):
    """
    Total payment records.
    """

    return len(hosteler.payments)