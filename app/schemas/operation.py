from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict


class InspectionCreate(BaseModel):
    contract_id: int
    inspection_type: Literal["MOVE_IN", "PERIODIC", "MOVE_OUT"]
    inspection_date: date
    checklist_json: Optional[dict[str, Any]] = None
    attachment_url: Optional[str] = None
    damage_cost: Decimal = Decimal("0.00")
    notes: Optional[str] = None


class InspectionResponse(InspectionCreate):
    inspection_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MaintenanceCreate(BaseModel):
    contract_id: int
    category: Literal["MINOR_REPAIR", "MAJOR_REPAIR", "RENOVATION"]
    responsible_party: Literal["LANDLORD", "TENANT"]
    description: str
    plan_document_url: Optional[str] = None
    written_approval: bool = False


class MaintenanceUpdate(BaseModel):
    written_approval: Optional[bool] = None
    status: Optional[Literal["OPEN", "IN_PROGRESS", "APPROVED", "REJECTED", "COMPLETED"]] = None


class MaintenanceResponse(MaintenanceCreate):
    request_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)