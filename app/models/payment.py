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


class RentPayment(Base):
    __tablename__ = "rent_payments"
    __table_args__ = (
        UniqueConstraint("contract_id", "billing_month", name="uq_contract_billing_month"),
    )

    payment_id = Column(BigInteger, primary_key=True, index=True)
    contract_id = Column(
        BigInteger, ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False
    )
    billing_month = Column(Date, nullable=False)
    payment_type = Column(String(20), nullable=False, default="REGULAR_RENT")
    due_date = Column(Date, nullable=False)
    amount_due = Column(Numeric(10, 2), nullable=False)
    amount_paid = Column(Numeric(10, 2), nullable=False, default=0.00)
    paid_date = Column(Date)
    warning_sent_count = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="PENDING")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    contract = relationship("Contract", back_populates="rent_payments")


class UtilityBill(Base):
    __tablename__ = "utility_bills"

    bill_id = Column(BigInteger, primary_key=True, index=True)
    contract_id = Column(
        BigInteger, ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=False
    )
    billing_month = Column(Date, nullable=False)
    utility_type = Column(String(20), nullable=False)
    amount = Column(Numeric(10, 2))
    receipt_url = Column(Text)
    verification_status = Column(String(20), nullable=False, default="PENDING_VERIFY")
    note = Column(Text)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())

    contract = relationship("Contract", back_populates="utility_bills")