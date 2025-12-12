from pydantic import BaseModel, Field
from datetime import datetime

class ProductBase(BaseModel):
    name: str
    sku: str
    price: float
    stock_qty: int
    warehouse_id: int

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    created_at: datetime = Field(default_factory=datetime.now)

class WarehouseBase(BaseModel):
    location: str
    capacity: int

class WarehouseCreate(WarehouseBase):
    pass

class WarehouseUpdate(WarehouseBase):
    pass

class WarehouseResponse(WarehouseBase):
    id: int
    created_at: datetime = Field(default_factory=datetime.now)