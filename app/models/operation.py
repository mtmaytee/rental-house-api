from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.core.database import Base


class PropertyInspection(Base):
    __tablename__ = "property_inspections"

    inspection_id = Column(BigInteger, primary_key=True, index=True)
    contract_id = Column(
        BigInteger, ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False
    )
    inspection_type = Column(String(20), nullable=False)
    inspection_date = Column(Date, nullable=False)
    checklist_json = Column(JSONB)
    attachment_url = Column(Text)
    damage_cost = Column(Numeric(10, 2), nullable=False, default=0.00)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    contract = relationship("Contract", back_populates="inspections")


class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"

    request_id = Column(BigInteger, primary_key=True, index=True)
    contract_id = Column(
        BigInteger, ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False
    )
    category = Column(String(20), nullable=False)
    responsible_party = Column(String(20), nullable=False)
    description = Column(Text, nullable=False)
    plan_document_url = Column(Text)
    written_approval = Column(Boolean, nullable=False, default=False)
    status = Column(String(20), nullable=False, default="OPEN")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    contract = relationship("Contract", back_populates="maintenance_requests")