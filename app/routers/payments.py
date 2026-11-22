from datetime import date
from decimal import Decimal
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Contract, RentPayment, UtilityBill
from app.schemas import (
    RecordPaymentRequest,
    RentPaymentResponse,
    UtilityBillCreate,
    UtilityBillResponse,
    UtilityBillVerify,
)
from app.services.overdue import check_overdue_payments, get_contract_overdue_summary

router = APIRouter(tags=["Payments & Utilities"])


@router.post("/payments/check-overdue", response_model=list[RentPaymentResponse])
def run_overdue_check(
    as_of_date: Optional[date] = Query(default=None),
    increment_warning: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    return check_overdue_payments(
        db=db,
        as_of_date=as_of_date,
        increment_warning=increment_warning,
    )


@router.get("/contracts/{contract_id}/overdue-summary")
def overdue_summary(contract_id: int, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return get_contract_overdue_summary(db=db, contract_id=contract_id)


@router.get("/contracts/{contract_id}/payments", response_model=list[RentPaymentResponse])
def get_contract_payments(contract_id: int, db: Session = Depends(get_db)):
    return (
        db.query(RentPayment)
        .filter(RentPayment.contract_id == contract_id)
        .order_by(RentPayment.billing_month.asc())
        .all()
    )


@router.post("/contracts/{contract_id}/payments/pay", response_model=list[RentPaymentResponse])
def record_rent_payment(contract_id: int, req: RecordPaymentRequest, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    payments = (
        db.query(RentPayment)
        .filter(
            RentPayment.contract_id == contract_id,
            RentPayment.status.in_(["PENDING", "PARTIAL", "OVERDUE"]),
        )
        .order_by(RentPayment.billing_month.asc())
        .all()
    )

    remaining = Decimal(str(req.amount))
    for p in payments:
        if remaining <= 0:
            break
        due_left = Decimal(str(p.amount_due)) - Decimal(str(p.amount_paid))
        if due_left <= 0:
            continue

        apply_amt = min(remaining, due_left)
        p.amount_paid = Decimal(str(p.amount_paid)) + apply_amt
        p.paid_date = req.paid_date
        remaining -= apply_amt

        if Decimal(str(p.amount_paid)) >= Decimal(str(p.amount_due)):
            p.status = "PAID"
        else:
            p.status = "PARTIAL"

    db.commit()
    return get_contract_payments(contract_id, db)


@router.post("/utility-bills", response_model=UtilityBillResponse, status_code=status.HTTP_201_CREATED)
def create_utility_bill(payload: UtilityBillCreate, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == payload.contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    bill = UtilityBill(**payload.model_dump())
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill


@router.get("/utility-bills", response_model=list[UtilityBillResponse])
def list_utility_bills(
    contract_id: Optional[int] = None,
    utility_type: Optional[Literal["WATER", "ELECTRICITY", "PHONE"]] = None,
    verification_status: Optional[Literal["PENDING_VERIFY", "VERIFIED", "REJECTED"]] = None,
    db: Session = Depends(get_db),
):
    query = db.query(UtilityBill)
    if contract_id is not None:
        query = query.filter(UtilityBill.contract_id == contract_id)
    if utility_type is not None:
        query = query.filter(UtilityBill.utility_type == utility_type)
    if verification_status is not None:
        query = query.filter(UtilityBill.verification_status == verification_status)
    return query.order_by(UtilityBill.billing_month.desc(), UtilityBill.bill_id.desc()).all()


@router.get("/utility-bills/{bill_id}", response_model=UtilityBillResponse)
def get_utility_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(UtilityBill).filter(UtilityBill.bill_id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Utility bill not found")
    return bill


@router.patch("/utility-bills/{bill_id}", response_model=UtilityBillResponse)
def update_utility_bill(bill_id: int, payload: UtilityBillVerify, db: Session = Depends(get_db)):
    bill = db.query(UtilityBill).filter(UtilityBill.bill_id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Utility bill not found")

    bill.verification_status = payload.verification_status
    if payload.note is not None:
        bill.note = payload.note

    db.commit()
    db.refresh(bill)
    return bill


@router.delete("/utility-bills/{bill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_utility_bill(bill_id: int, db: Session = Depends(get_db)):
    bill = db.query(UtilityBill).filter(UtilityBill.bill_id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Utility bill not found")
    db.delete(bill)
    db.commit()