from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class WitnessInput(BaseModel):
    full_name: str
    signature_order: Literal[1, 2]


class WitnessResponse(WitnessInput):
    witness_id: int

    model_config = ConfigDict(from_attributes=True)


class ContractCreate(BaseModel):
    property_id: int
    landlord_id: int
    tenant_id: int
    signed_location: Optional[str] = None
    signed_date: date
    actual_move_in_date: date
    start_date: date
    end_date: date
    monthly_rent: Decimal = Decimal("10000.00")
    deposit_amount: Decimal = Decimal("10000.00")
    advance_months: int = Field(default=1, ge=0)
    payment_due_day: int = Field(ge=1, le=31)
    witnesses: list[WitnessInput] = []


class ContractUpdate(BaseModel):
    end_date: Optional[date] = None
    payment_due_day: Optional[int] = Field(default=None, ge=1, le=31)
    deposit_status: Optional[Literal["HELD", "REFUNDED", "FORFEITED"]] = None
    termination_reason: Optional[str] = None
    status: Optional[Literal["ACTIVE", "EXPIRED", "TERMINATED"]] = None


class ContractResponse(BaseModel):
    contract_id: int
    property_id: int
    landlord_id: int
    tenant_id: int
    signed_location: Optional[str] = None
    signed_date: date
    actual_move_in_date: date
    start_date: date
    end_date: date
    monthly_rent: Decimal
    deposit_amount: Decimal
    advance_months: int
    payment_due_day: int
    deposit_status: str
    termination_reason: Optional[str] = None
    status: str
    created_at: datetime
    witnesses: list[WitnessResponse] = []

    model_config = ConfigDict(from_attributes=True)