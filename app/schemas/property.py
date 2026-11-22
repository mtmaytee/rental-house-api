from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict


class PropertyBase(BaseModel):
    owner_id: int
    house_no: str
    alley: Optional[str] = None
    road: Optional[str] = None
    subdistrict: Optional[str] = None
    district: Optional[str] = None
    province: Optional[str] = None
    parking_slot: Optional[str] = None
    monthly_common_fee: Decimal = Decimal("0.00")
    status: Literal["AVAILABLE", "RENTED", "MAINTENANCE"] = "AVAILABLE"


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    house_no: Optional[str] = None
    alley: Optional[str] = None
    road: Optional[str] = None
    subdistrict: Optional[str] = None
    district: Optional[str] = None
    province: Optional[str] = None
    parking_slot: Optional[str] = None
    monthly_common_fee: Optional[Decimal] = None
    status: Optional[Literal["AVAILABLE", "RENTED", "MAINTENANCE"]] = None


class PropertyResponse(PropertyBase):
    property_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)