from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from typing import List
import math
from datetime import datetime

from ..database import get_db
from ..models.supply_chain_model import Part, Supplier
from ..schemas.supply_chain_schema import (
    PartResponse,
    PartCreate,
    PartUpdate,
    SupplierResponse,
    SupplierCreate,
    SupplierUpdate,
    EOQResponse
)

router = APIRouter()

# Part routes
@router.get("/", response_model=List[PartResponse])
def list_parts(db: Session = Depends(get_db)):
    # Initialize database session
    # Query all Part records from database
    parts = db.query(Part).all()
    # Serialize Part objects to PartResponse schema
    # Return list of serialized parts
    return parts

@router.post("/", response_model=PartResponse)
def create_part(part_data: PartCreate, db: Session = Depends(get_db)):
    # Validate request body against PartCreate schema
    # Initialize database session
    # Create new Part object with provided data
    new_part = Part(**part_data.model_dump())
    # Set created_at timestamp
    new_part.created_at = datetime.utcnow()
    # Save Part object to database
    db.add(new_part)
    db.commit()
    db.refresh(new_part)
    # Serialize created Part to PartResponse schema
    # Return serialized part
    return new_part

@router.get("/{id}", response_model=PartResponse)
def get_part(id: int = Path(...), db: Session = Depends(get_db)):
    # Extract part ID from path parameter
    # Initialize database session
    # Query Part record by ID from database
    part = db.query(Part).filter(Part.id == id).first()
    # Raise 404 error if part not found
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    # Serialize Part object to PartResponse schema
    # Return serialized part
    return part

@router.put("/{id}", response_model=PartResponse)
def update_part(part_data: PartUpdate, id: int = Path(...), db: Session = Depends(get_db)):
    # Extract part ID from path parameter
    # Validate request body against PartUpdate schema
    # Initialize database session
    # Query Part record by ID from database
    part = db.query(Part).filter(Part.id == id).first()
    # Raise 404 error if part not found
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    # Update Part object with provided data
    update_data = part_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(part, key, value)
    # Set updated_at timestamp
    part.updated_at = datetime.utcnow()
    # Save updated Part to database
    db.commit()
    db.refresh(part)
    # Serialize updated Part to PartResponse schema
    # Return serialized part
    return part

@router.delete("/{id}")
def delete_part(id: int = Path(...), db: Session = Depends(get_db)):
    # Extract part ID from path parameter
    # Initialize database session
    # Query Part record by ID from database
    part = db.query(Part).filter(Part.id == id).first()
    # Raise 404 error if part not found
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    # Delete Part object from database
    db.delete(part)
    # Commit transaction
    db.commit()
    # Return 204 No Content
    return {"status": "deleted"}

# Supplier routes
@router.get("/suppliers", response_model=List[SupplierResponse])
def list_suppliers(db: Session = Depends(get_db)):
    # Initialize database session
    # Query all Supplier records from database
    suppliers = db.query(Supplier).all()
    # Serialize Supplier objects to SupplierResponse schema
    # Return list of serialized suppliers
    return suppliers

@router.post("/suppliers", response_model=SupplierResponse)
def create_supplier(supplier_data: SupplierCreate, db: Session = Depends(get_db)):
    # Validate request body against SupplierCreate schema
    # Initialize database session
    # Create new Supplier object with provided data
    new_supplier = Supplier(**supplier_data.model_dump())
    # Set created_at timestamp
    new_supplier.created_at = datetime.utcnow()
    # Save Supplier object to database
    db.add(new_supplier)
    db.commit()
    db.refresh(new_supplier)
    # Serialize created Supplier to SupplierResponse schema
    # Return serialized supplier
    return new_supplier

@router.get("/suppliers/{id}", response_model=SupplierResponse)
def get_supplier(id: int = Path(...), db: Session = Depends(get_db)):
    # Extract supplier ID from path parameter
    # Initialize database session
    # Query Supplier record by ID from database
    supplier = db.query(Supplier).filter(Supplier.id == id).first()
    # Raise 404 error if supplier not found
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    # Serialize Supplier object to SupplierResponse schema
    # Return serialized supplier
    return supplier

@router.put("/suppliers/{id}", response_model=SupplierResponse)
def update_supplier(supplier_data: SupplierUpdate, id: int = Path(...), db: Session = Depends(get_db)):
    # Extract supplier ID from path parameter
    # Validate request body against SupplierUpdate schema
    # Initialize database session
    # Query Supplier record by ID from database
    supplier = db.query(Supplier).filter(Supplier.id == id).first()
    # Raise 404 error if supplier not found
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    # Update Supplier object with provided data
    update_data = supplier_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(supplier, key, value)
    # Set updated_at timestamp
    supplier.updated_at = datetime.utcnow()
    # Save updated Supplier to database
    db.commit()
    db.refresh(supplier)
    # Serialize updated Supplier to SupplierResponse schema
    # Return serialized supplier
    return supplier

@router.delete("/suppliers/{id}")
def delete_supplier(id: int = Path(...), db: Session = Depends(get_db)):
    # Extract supplier ID from path parameter
    # Initialize database session
    # Query Supplier record by ID from database
    supplier = db.query(Supplier).filter(Supplier.id == id).first()
    # Raise 404 error if supplier not found
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    # Delete Supplier object from database
    db.delete(supplier)
    # Commit transaction
    db.commit()
    # Return 204 No Content
    return {"status": "deleted"}

# EOQ calculation route
@router.get("/{id}/reorder-calculation", response_model=EOQResponse)
def calculate_eoq(id: int = Path(...), db: Session = Depends(get_db)):
    # Extract part ID from path parameter
    # Initialize database session
    # Query Part record by ID from database
    part = db.query(Part).filter(Part.id == id).first()
    # Raise 404 error if part not found
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    # Calculate annual demand (assuming 365 days * daily usage rate)
    # For this example, we'll assume daily usage is 10 units
    daily_usage = 10
    annual_demand = 365 * daily_usage
    # Calculate setup cost (fixed at $100)
    setup_cost = 100.0
    # Calculate holding cost (20% of unit cost)
    holding_cost = 0.20 * part.unit_cost
    # Apply EOQ formula: sqrt(2 * Demand * SetupCost / HoldingCost)
    if holding_cost == 0:
        raise HTTPException(status_code=400, detail="Holding cost cannot be zero")
    eoq = math.sqrt((2 * annual_demand * setup_cost) / holding_cost)
    # Return calculated optimal quantity in EOQResponse schema
    return EOQResponse(
        part_id=part.id,
        annual_demand=annual_demand,
        setup_cost=setup_cost,
        holding_cost=holding_cost,
        optimal_order_quantity=eoq
    )