from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import Contract, MaintenanceRequest, PropertyInspection
from app.schemas import (
    InspectionCreate,
    InspectionResponse,
    MaintenanceCreate,
    MaintenanceResponse,
    MaintenanceUpdate,
)

router = APIRouter(tags=["Inspections & Maintenance"])


# --- Inspections ---
@router.post("/inspections", response_model=InspectionResponse, status_code=status.HTTP_201_CREATED)
def create_inspection(payload: InspectionCreate, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == payload.contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    item = PropertyInspection(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/inspections", response_model=list[InspectionResponse])
def list_inspections(contract_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(PropertyInspection)
    if contract_id:
        query = query.filter(PropertyInspection.contract_id == contract_id)
    return query.order_by(PropertyInspection.inspection_id.desc()).all()


@router.delete("/inspections/{inspection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inspection(inspection_id: int, db: Session = Depends(get_db)):
    item = db.query(PropertyInspection).filter(PropertyInspection.inspection_id == inspection_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Inspection not found")
    db.delete(item)
    db.commit()


# --- Maintenance Requests ---
@router.post("/maintenance", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
def create_maintenance(payload: MaintenanceCreate, db: Session = Depends(get_db)):
    contract = db.query(Contract).filter(Contract.contract_id == payload.contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    req = MaintenanceRequest(**payload.model_dump())
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/maintenance", response_model=list[MaintenanceResponse])
def list_maintenance(contract_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(MaintenanceRequest)
    if contract_id:
        query = query.filter(MaintenanceRequest.contract_id == contract_id)
    return query.order_by(MaintenanceRequest.request_id.desc()).all()


@router.patch("/maintenance/{request_id}", response_model=MaintenanceResponse)
def update_maintenance(request_id: int, payload: MaintenanceUpdate, db: Session = Depends(get_db)):
    req = db.query(MaintenanceRequest).filter(MaintenanceRequest.request_id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Maintenance request not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(req, k, v)
    db.commit()
    db.refresh(req)
    return req


@router.delete("/maintenance/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance(request_id: int, db: Session = Depends(get_db)):
    req = db.query(MaintenanceRequest).filter(MaintenanceRequest.request_id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Maintenance request not found")
    db.delete(req)
    db.commit()