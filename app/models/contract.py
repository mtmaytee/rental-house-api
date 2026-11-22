from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class Contract(Base):
    __tablename__ = "contracts"

    contract_id = Column(BigInteger, primary_key=True, index=True)
    property_id = Column(BigInteger, ForeignKey("properties.property_id"), nullable=False)
    landlord_id = Column(BigInteger, ForeignKey("users.user_id"), nullable=False)
    tenant_id = Column(BigInteger, ForeignKey("users.user_id"), nullable=False)
    signed_location = Column(String(255))
    signed_date = Column(Date, nullable=False)
    actual_move_in_date = Column(Date, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    monthly_rent = Column(Numeric(10, 2), nullable=False, default=10000.00)
    deposit_amount = Column(Numeric(10, 2), nullable=False, default=10000.00)
    advance_months = Column(Integer, nullable=False, default=1)
    payment_due_day = Column(Integer, nullable=False)
    deposit_status = Column(String(20), nullable=False, default="HELD")
    termination_reason = Column(Text)
    status = Column(String(20), nullable=False, default="ACTIVE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    property = relationship("Property", back_populates="contracts")
    landlord = relationship(
        "User", back_populates="landlord_contracts", foreign_keys=[landlord_id]
    )
    tenant = relationship(
        "User", back_populates="tenant_contracts", foreign_keys=[tenant_id]
    )
    rent_payments = relationship(
        "RentPayment", back_populates="contract", cascade="all, delete-orphan"
    )
    utility_bills = relationship(
        "UtilityBill", back_populates="contract", cascade="all, delete-orphan"
    )
    inspections = relationship(
        "PropertyInspection", back_populates="contract", cascade="all, delete-orphan"
    )
    maintenance_requests = relationship(
        "MaintenanceRequest", back_populates="contract", cascade="all, delete-orphan"
    )
    witnesses = relationship(
        "ContractWitness", back_populates="contract", cascade="all, delete-orphan"
    )


class ContractWitness(Base):
    __tablename__ = "contract_witnesses"
    __table_args__ = (
        UniqueConstraint("contract_id", "signature_order", name="uq_contract_witness_order"),
    )

    witness_id = Column(BigInteger, primary_key=True, index=True)
    contract_id = Column(
        BigInteger, ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False
    )
    full_name = Column(String(150), nullable=False)
    signature_order = Column(Integer, nullable=False)

    contract = relationship("Contract", back_populates="witnesses")