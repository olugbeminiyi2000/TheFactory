from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List

# Part Schemas
class PartBase(BaseModel):
    sku: str
    name: str
    current_stock: int
    unit_cost: float
    lead_time_days: int

class PartCreate(PartBase):
    pass

class PartUpdate(BaseModel):
    sku: Optional[str] = None
    name: Optional[str] = None
    current_stock: Optional[int] = None
    unit_cost: Optional[float] = None
    lead_time_days: Optional[int] = None

class PartResponse(PartBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

# Supplier Schemas
class SupplierBase(BaseModel):
    name: str
    rating: float

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    rating: Optional[float] = None

class SupplierResponse(SupplierBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

# EOQ Schema
class EOQResponse(BaseModel):
    part_id: int
    annual_demand: float
    setup_cost: float
    holding_cost: float
    optimal_order_quantity: float
    
    model_config = ConfigDict(from_attributes=True)