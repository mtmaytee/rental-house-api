from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict


class UserBase(BaseModel):
    role: Literal["LANDLORD", "TENANT"]
    full_name: str
    age: Optional[int] = None
    id_card_no: Optional[str] = None
    phone: Optional[str] = None
    line_id: Optional[str] = None
    address_no: Optional[str] = None
    alley: Optional[str] = None
    road: Optional[str] = None
    subdistrict: Optional[str] = None
    district: Optional[str] = None
    province: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    id_card_no: Optional[str] = None
    phone: Optional[str] = None
    line_id: Optional[str] = None
    address_no: Optional[str] = None
    alley: Optional[str] = None
    road: Optional[str] = None
    subdistrict: Optional[str] = None
    district: Optional[str] = None
    province: Optional[str] = None


class UserResponse(UserBase):
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)