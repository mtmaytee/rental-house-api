from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Contract, ContractWitness, Property, RentPayment
from app.schemas import ContractCreate, ContractResponse
from app.services.billing import generate_billing_schedule
from app.schemas import ContractCreate, ContractResponse, ContractUpdate

router = APIRouter(prefix="/contracts", tags=["Contracts"])


@router.post("", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
def create_contract(payload: ContractCreate, db: Session = Depends(get_db)):
    prop = db.query(Property).filter(Property.property_id == payload.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")

    data = payload.model_dump(exclude={"witnesses"})
    contract = Contract(**data)
    db.add(contract)
    db.flush()

    for w in payload.witnesses:
        db.add(ContractWitness(contract_id=contract.contract_id, **w.model_dump()))

    schedules = generate_billing_schedule(
        start_date=contract.start_date,
        end_date=contract.end_date,
        monthly_rent=float(contract.monthly_rent),
        advance_months=contract.advance_months,
        payment_due_day=contract.payment_due_day,
        signed_date=contract.signed_date,
    )
    for item in schedules:
        db.add(RentPayment(contract_id=contract.contract_id, **item))

    prop.status = "RENTED"
    db.commit()
    db.refresh(contract)
    return contract


@router.get("", response_model=list[ContractResponse])
def list_contracts(db: Session = Depends(get_db)):
    return db.query(Contract).order_by(Contract.contract_id.desc()).all()

@router.get("/{contract_id}", response_model=ContractResponse)
def get_contract(contract_id: int, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.patch("/{contract_id}", response_model=ContractResponse)
def update_contract(contract_id: int, payload: ContractUpdate, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(contract, k, v)

    # ถ้าปิดหรือยกเลิกสัญญา คืนสถานะบ้านเป็น AVAILABLE
    if payload.status in ("EXPIRED", "TERMINATED"):
        prop = db.query(Property).filter(Property.property_id == contract.property_id).first()
        if prop:
            prop.status = "AVAILABLE"

    db.commit()
    db.refresh(contract)
    return contract


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contract(contract_id: int, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    db.delete(contract)
    db.commit()