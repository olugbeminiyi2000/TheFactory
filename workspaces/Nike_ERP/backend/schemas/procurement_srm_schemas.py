from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class SupplierBase(BaseModel):
    name: str
    type: str
    contact_info: str
    certifications: Optional[str] = None
    sustainability_rating: Optional[float] = None
    audit_history: Optional[str] = None


class SupplierCreateRequest(SupplierBase):
    pass


class SupplierUpdateRequest(SupplierBase):
    name: Optional[str] = None
    type: Optional[str] = None
    contact_info: Optional[str] = None


class SupplierResponse(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class SupplierListResponse(BaseModel):
    items: List[SupplierResponse]
    total: int
    skip: int
    limit: int
    model_config = ConfigDict(from_attributes=True)


class MaterialBase(BaseModel):
    name: str
    description: Optional[str] = None
    supplier_id: int
    unit_cost: float
    lead_time_days: int
    sustainability_score: Optional[float] = None


class MaterialCreateRequest(MaterialBase):
    pass


class MaterialUpdateRequest(MaterialBase):
    name: Optional[str] = None
    supplier_id: Optional[int] = None
    unit_cost: Optional[float] = None
    lead_time_days: Optional[int] = None


class MaterialResponse(MaterialBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class MaterialListResponse(BaseModel):
    items: List[MaterialResponse]
    total: int
    skip: int
    limit: int
    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderBase(BaseModel):
    supplier_id: int
    order_date: date
    delivery_date: date
    status: str
    total_amount: float
    incoterm: str


class PurchaseOrderCreateRequest(PurchaseOrderBase):
    pass


class PurchaseOrderUpdateRequest(PurchaseOrderBase):
    supplier_id: Optional[int] = None
    status: Optional[str] = None
    total_amount: Optional[float] = None


class PurchaseOrderResponse(PurchaseOrderBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderListResponse(BaseModel):
    items: List[PurchaseOrderResponse]
    total: int
    skip: int
    limit: int
    model_config = ConfigDict(from_attributes=True)


class QualityCheckBase(BaseModel):
    po_id: int
    inspector_id: int
    check_date: datetime
    defects_found: Optional[str] = None
    photos: Optional[str] = None
    status: str


class QualityCheckCreateRequest(QualityCheckBase):
    pass


class QualityCheckUpdateRequest(QualityCheckBase):
    po_id: Optional[int] = None
    status: Optional[str] = None


class QualityCheckResponse(QualityCheckBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class QualityCheckListResponse(BaseModel):
    items: List[QualityCheckResponse]
    total: int
    skip: int
    limit: int
    model_config = ConfigDict(from_attributes=True)


class InvoiceBase(BaseModel):
    po_id: int
    invoice_number: str
    amount: float
    issue_date: date
    due_date: date
    status: str


class InvoiceCreateRequest(InvoiceBase):
    pass


class InvoiceUpdateRequest(InvoiceBase):
    po_id: Optional[int] = None
    status: Optional[str] = None
    amount: Optional[float] = None


class InvoiceResponse(InvoiceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class InvoiceListResponse(BaseModel):
    items: List[InvoiceResponse]
    total: int
    skip: int
    limit: int
    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    message: str
    model_config = ConfigDict(from_attributes=True)