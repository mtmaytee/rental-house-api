from sqlalchemy import BigInteger, Column, DateTime, Integer, String, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(BigInteger, primary_key=True, index=True)
    role = Column(String(20), nullable=False)  # LANDLORD, TENANT
    full_name = Column(String(150), nullable=False)
    age = Column(Integer)
    id_card_no = Column(String(20))
    phone = Column(String(20))
    line_id = Column(String(100))
    address_no = Column(String(50))
    alley = Column(String(100))
    road = Column(String(100))
    subdistrict = Column(String(100))
    district = Column(String(100))
    province = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owned_properties = relationship("Property", back_populates="owner")
    landlord_contracts = relationship(
        "Contract", back_populates="landlord", foreign_keys="Contract.landlord_id"
    )
    tenant_contracts = relationship(
        "Contract", back_populates="tenant", foreign_keys="Contract.tenant_id"
    )