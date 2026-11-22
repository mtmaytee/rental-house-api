from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Property(Base):
    __tablename__ = "properties"

    property_id = Column(BigInteger, primary_key=True, index=True)
    owner_id = Column(BigInteger, ForeignKey("users.user_id"), nullable=False)
    house_no = Column(String(50), nullable=False)
    alley = Column(String(100))
    road = Column(String(100))
    subdistrict = Column(String(100))
    district = Column(String(100))
    province = Column(String(100))
    parking_slot = Column(String(100))
    monthly_common_fee = Column(Numeric(10, 2), nullable=False, default=0.00)
    status = Column(String(20), nullable=False, default="AVAILABLE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="owned_properties")
    contracts = relationship("Contract", back_populates="property")