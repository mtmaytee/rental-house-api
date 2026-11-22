from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class RentPaymentResponse(BaseModel):
    payment_id: int
    contract_id: int
    billing_month: date
    payment_type: Literal["ADVANCE_RENT", "REGULAR_RENT"]
    due_date: date
    amount_due: Decimal
    amount_paid: Decimal
    paid_date: Optional[date] = None
    warning_sent_count: int
    status: Literal["PENDING", "PARTIAL", "PAID", "OVERDUE", "FORFEITED"]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecordPaymentRequest(BaseModel):
    amount: Decimal = Field(gt=0)
    paid_date: date


class UtilityBillCreate(BaseModel):
    contract_id: int
    billing_month: date
    utility_type: Literal["WATER", "ELECTRICITY", "PHONE"]
    amount: Optional[Decimal] = None
    receipt_url: Optional[str] = None
    note: Optional[str] = None


class UtilityBillVerify(BaseModel):
    verification_status: Literal["VERIFIED", "REJECTED"]
    note: Optional[str] = None


class UtilityBillResponse(UtilityBillCreate):
    bill_id: int
    verification_status: Literal["PENDING_VERIFY", "VERIFIED", "REJECTED"]
    submitted_at: datetime

    model_config = ConfigDict(from_attributes=True)