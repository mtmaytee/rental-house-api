from datetime import date
from dateutil.relativedelta import relativedelta

def generate_billing_schedule(
    start_date: date,
    end_date: date,
    monthly_rent: float,
    advance_months: int,
    payment_due_day: int,
    signed_date: date,
):
    schedules = []
    current_month = date(start_date.year, start_date.month, 1)
    last_month = date(end_date.year, end_date.month, 1)
    index = 0

    while current_month <= last_month:
        is_advance = index < advance_months
        due_date = signed_date if is_advance else date(
            current_month.year,
            current_month.month,
            min(payment_due_day, 28),
        )
        schedules.append({
            "billing_month": current_month,
            "payment_type": "ADVANCE_RENT" if is_advance else "REGULAR_RENT",
            "due_date": due_date,
            "amount_due": monthly_rent,
            "amount_paid": monthly_rent if is_advance else 0.0,
            "paid_date": signed_date if is_advance else None,
            "status": "PAID" if is_advance else "PENDING",
        })
        current_month += relativedelta(months=1)
        index += 1

    return schedules