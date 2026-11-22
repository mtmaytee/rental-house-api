from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models import Contract, RentPayment


def check_overdue_payments(db: Session, as_of_date: date | None = None, increment_warning: bool = False):
    today = as_of_date or date.today()

    overdue_rows = (
        db.query(RentPayment)
        .join(Contract, RentPayment.contract_id == Contract.contract_id)
        .filter(
            Contract.status == "ACTIVE",
            RentPayment.due_date < today,
            RentPayment.status.in_(["PENDING", "PARTIAL", "OVERDUE"]),
        )
        .all()
    )

    updated = []
    for p in overdue_rows:
        p.status = "OVERDUE"
        if increment_warning:
            p.warning_sent_count += 1
        updated.append(p)

    db.commit()
    return updated


def get_contract_overdue_summary(db: Session, contract_id: int):
    rows = (
        db.query(RentPayment)
        .filter(
            RentPayment.contract_id == contract_id,
            RentPayment.status.in_(["PENDING", "PARTIAL", "OVERDUE"]),
        )
        .order_by(RentPayment.billing_month.asc())
        .all()
    )

    overdue_items = [r for r in rows if r.status == "OVERDUE"]
    total_unpaid = sum(
        (Decimal(str(r.amount_due)) - Decimal(str(r.amount_paid))) for r in rows
    )
    total_overdue_only = sum(
        (Decimal(str(r.amount_due)) - Decimal(str(r.amount_paid))) for r in overdue_items
    )

    return {
        "contract_id": contract_id,
        "overdue_months_count": len(overdue_items),
        "total_overdue_amount": total_overdue_only,
        "total_unpaid_amount": total_unpaid,
        "is_severe_overdue": len(overdue_items) >= 2,
        "overdue_bills": overdue_items,
    }