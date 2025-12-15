from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime

from ..database import get_db
from ..models import Supplier as SupplierModel, Material as MaterialModel, PurchaseOrder as PurchaseOrderModel, QualityCheck as QualityCheckModel, Invoice as InvoiceModel
from ..schemas.procurement_srm_schemas import (
    SupplierResponse, SupplierListResponse, SupplierCreateRequest, SupplierUpdateRequest,
    MaterialResponse, MaterialListResponse, MaterialCreateRequest, MaterialUpdateRequest,
    PurchaseOrderResponse, PurchaseOrderListResponse, PurchaseOrderCreateRequest, PurchaseOrderUpdateRequest,
    QualityCheckResponse, QualityCheckListResponse, QualityCheckCreateRequest, QualityCheckUpdateRequest,
    InvoiceResponse, InvoiceListResponse, InvoiceCreateRequest, InvoiceUpdateRequest,
    DeleteResponse
)

router = APIRouter()

# Supplier Routes
@router.get("/suppliers", response_model=SupplierListResponse)
def list_suppliers(
    skip: int = 0,
    limit: int = 100,
    name: Optional[str] = Query(None),
    supplier_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for suppliers based on filters
    query = db.query(SupplierModel)
    if name:
        query = query.filter(SupplierModel.name.contains(name))
    if supplier_type:
        query = query.filter(SupplierModel.type == supplier_type)
    
    suppliers = query.offset(skip).limit(limit).all()
    total = query.count()
    # Return paginated list of suppliers
    return {"items": suppliers, "total": total, "skip": skip, "limit": limit}

@router.post("/suppliers", response_model=SupplierResponse)
def create_supplier(
    supplier: SupplierCreateRequest,
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate supplier data against schema
    # Insert new supplier record into database
    db_supplier = SupplierModel(**supplier.model_dump())
    db.add(db_supplier)
    db.commit()
    db.refresh(db_supplier)
    # Generate audit log entry for creation
    # Return created supplier record
    return db_supplier

@router.get("/suppliers/{id}", response_model=SupplierResponse)
def get_supplier(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for supplier by ID
    supplier = db.query(SupplierModel).filter(SupplierModel.id == id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    # Return supplier details if found
    return supplier

@router.put("/suppliers/{id}", response_model=SupplierResponse)
def update_supplier(
    supplier: SupplierUpdateRequest,
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate supplier update data
    # Query database for existing supplier
    db_supplier = db.query(SupplierModel).filter(SupplierModel.id == id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    # Update supplier record with new data
    for key, value in supplier.model_dump(exclude_unset=True).items():
        setattr(db_supplier, key, value)
    db_supplier.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_supplier)
    # Generate audit log entry for update
    # Return updated supplier record
    return db_supplier

@router.delete("/suppliers/{id}", response_model=DeleteResponse)
def delete_supplier(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Check if supplier has active POs or materials
    material_count = db.query(MaterialModel).filter(MaterialModel.supplier_id == id).count()
    po_count = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.supplier_id == id).count()
    
    if material_count > 0 or po_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete supplier with associated materials or purchase orders")
    
    # Query database for existing supplier
    db_supplier = db.query(SupplierModel).filter(SupplierModel.id == id).first()
    if not db_supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    # If no dependencies, delete supplier record
    db.delete(db_supplier)
    db.commit()
    # Generate audit log entry for deletion
    # Return success confirmation
    return {"message": "Supplier deleted successfully"}

# Material Routes
@router.get("/materials", response_model=MaterialListResponse)
def list_materials(
    skip: int = 0,
    limit: int = 100,
    name: Optional[str] = Query(None),
    supplier_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for materials with supplier joins
    query = db.query(MaterialModel)
    if name:
        query = query.filter(MaterialModel.name.contains(name))
    if supplier_id:
        query = query.filter(MaterialModel.supplier_id == supplier_id)
    
    materials = query.offset(skip).limit(limit).all()
    total = query.count()
    # Apply any requested filters
    # Return paginated list of materials
    return {"items": materials, "total": total, "skip": skip, "limit": limit}

@router.post("/materials", response_model=MaterialResponse)
def create_material(
    material: MaterialCreateRequest,
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate material data including supplier reference
    supplier = db.query(SupplierModel).filter(SupplierModel.id == material.supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=400, detail="Supplier not found")
    
    # Insert new material record into database
    db_material = MaterialModel(**material.model_dump())
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    # Generate audit log entry for creation
    # Return created material record
    return db_material

@router.get("/materials/{id}", response_model=MaterialResponse)
def get_material(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for material by ID with supplier info
    material = db.query(MaterialModel).filter(MaterialModel.id == id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    # Return material details if found
    return material

@router.put("/materials/{id}", response_model=MaterialResponse)
def update_material(
    material: MaterialUpdateRequest,
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate material update data
    # Query database for existing material
    db_material = db.query(MaterialModel).filter(MaterialModel.id == id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="Material not found")
    
    # Check supplier exists if being updated
    if material.supplier_id and material.supplier_id != db_material.supplier_id:
        supplier = db.query(SupplierModel).filter(SupplierModel.id == material.supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=400, detail="Supplier not found")
    
    # Update material record with new data
    for key, value in material.model_dump(exclude_unset=True).items():
        setattr(db_material, key, value)
    db_material.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_material)
    # Generate audit log entry for update
    # Return updated material record
    return db_material

@router.delete("/materials/{id}", response_model=DeleteResponse)
def delete_material(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Check if material is referenced in any POs
    # TODO: Check if material is referenced in any PO line items (would need PO line item model)
    
    # Query database for existing material
    db_material = db.query(MaterialModel).filter(MaterialModel.id == id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="Material not found")
    
    # If not referenced, delete material record
    db.delete(db_material)
    db.commit()
    # Generate audit log entry for deletion
    # Return success confirmation
    return {"message": "Material deleted successfully"}

# Purchase Order Routes
@router.get("/purchase-orders", response_model=PurchaseOrderListResponse)
def list_purchase_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(None),
    supplier_id: Optional[int] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for POs with supplier joins
    query = db.query(PurchaseOrderModel)
    if status:
        query = query.filter(PurchaseOrderModel.status == status)
    if supplier_id:
        query = query.filter(PurchaseOrderModel.supplier_id == supplier_id)
    if start_date:
        query = query.filter(PurchaseOrderModel.order_date >= start_date)
    if end_date:
        query = query.filter(PurchaseOrderModel.order_date <= end_date)
    
    pos = query.offset(skip).limit(limit).all()
    total = query.count()
    # Apply any requested filters (status, date range, supplier)
    # Return paginated list of POs
    return {"items": pos, "total": total, "skip": skip, "limit": limit}

@router.post("/purchase-orders", response_model=PurchaseOrderResponse)
def create_purchase_order(
    po: PurchaseOrderCreateRequest,
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate PO data including supplier reference
    supplier = db.query(SupplierModel).filter(SupplierModel.id == po.supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=400, detail="Supplier not found")
    
    # Calculate total amount based on line items
    # TODO: Implement line items calculation when line item model is available
    
    # Insert new PO record into database
    db_po = PurchaseOrderModel(**po.model_dump())
    db.add(db_po)
    db.commit()
    db.refresh(db_po)
    # Generate audit log entry for creation
    # Return created PO record
    return db_po

@router.get("/purchase-orders/{id}", response_model=PurchaseOrderResponse)
def get_purchase_order(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for PO by ID with supplier info
    po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == id).first()
    if not po:
        raise HTTPException(status_code=404, detail="Purchase Order not found")
    # Return PO details if found
    return po

@router.put("/purchase-orders/{id}", response_model=PurchaseOrderResponse)
def update_purchase_order(
    po: PurchaseOrderUpdateRequest,
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Validate PO update data
    # Query database for existing PO
    db_po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == id).first()
    if not db_po:
        raise HTTPException(status_code=404, detail="Purchase Order not found")
    
    # Check supplier exists if being updated
    if po.supplier_id and po.supplier_id != db_po.supplier_id:
        supplier = db.query(SupplierModel).filter(SupplierModel.id == po.supplier_id).first()
        if not supplier:
            raise HTTPException(status_code=400, detail="Supplier not found")
    
    # Update PO record with new data
    for key, value in po.model_dump(exclude_unset=True).items():
        setattr(db_po, key, value)
    db_po.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_po)
    # Generate audit log entry for update
    # Return updated PO record
    return db_po

@router.delete("/purchase-orders/{id}", response_model=DeleteResponse)
def delete_purchase_order(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify procurement manager role
    # Check if PO has associated quality checks or invoices
    qc_count = db.query(QualityCheckModel).filter(QualityCheckModel.po_id == id).count()
    invoice_count = db.query(InvoiceModel).filter(InvoiceModel.po_id == id).count()
    
    if qc_count > 0 or invoice_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete PO with associated quality checks or invoices")
    
    # Query database for existing PO
    db_po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == id).first()
    if not db_po:
        raise HTTPException(status_code=404, detail="Purchase Order not found")
    
    # If no dependencies, delete PO record
    db.delete(db_po)
    db.commit()
    # Generate audit log entry for deletion
    # Return success confirmation
    return {"message": "Purchase Order deleted successfully"}

# Quality Check Routes
@router.get("/quality-checks", response_model=QualityCheckListResponse)
def list_quality_checks(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for quality checks with PO joins
    query = db.query(QualityCheckModel)
    if status:
        query = query.filter(QualityCheckModel.status == status)
    if start_date:
        query = query.filter(QualityCheckModel.check_date >= start_date)
    if end_date:
        query = query.filter(QualityCheckModel.check_date <= end_date)
    
    quality_checks = query.offset(skip).limit(limit).all()
    total = query.count()
    # Apply any requested filters (date range, status)
    # Return paginated list of quality checks
    return {"items": quality_checks, "total": total, "skip": skip, "limit": limit}

@router.post("/quality-checks", response_model=QualityCheckResponse)
def create_quality_check(
    qc: QualityCheckCreateRequest,
    db: Session = Depends(get_db)
):
    # Authenticate user and verify quality auditor role
    # Validate quality check data including PO reference
    po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == qc.po_id).first()
    if not po:
        raise HTTPException(status_code=400, detail="Purchase Order not found")
    
    # Insert new quality check record into database
    db_qc = QualityCheckModel(**qc.model_dump())
    db.add(db_qc)
    db.commit()
    db.refresh(db_qc)
    # Generate audit log entry for creation
    # Return created quality check record
    return db_qc

@router.get("/quality-checks/{id}", response_model=QualityCheckResponse)
def get_quality_check(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for quality check by ID with PO info
    qc = db.query(QualityCheckModel).filter(QualityCheckModel.id == id).first()
    if not qc:
        raise HTTPException(status_code=404, detail="Quality Check not found")
    # Return quality check details if found
    return qc

@router.put("/quality-checks/{id}", response_model=QualityCheckResponse)
def update_quality_check(
    qc: QualityCheckUpdateRequest,
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify quality auditor role
    # Validate quality check update data
    # Query database for existing quality check
    db_qc = db.query(QualityCheckModel).filter(QualityCheckModel.id == id).first()
    if not db_qc:
        raise HTTPException(status_code=404, detail="Quality Check not found")
    
    # Check PO exists if being updated
    if qc.po_id and qc.po_id != db_qc.po_id:
        po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == qc.po_id).first()
        if not po:
            raise HTTPException(status_code=400, detail="Purchase Order not found")
    
    # Update quality check record with new data
    for key, value in qc.model_dump(exclude_unset=True).items():
        setattr(db_qc, key, value)
    db_qc.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_qc)
    # Generate audit log entry for update
    # Return updated quality check record
    return db_qc

@router.delete("/quality-checks/{id}", response_model=DeleteResponse)
def delete_quality_check(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify quality auditor role
    # Query database for existing quality check
    db_qc = db.query(QualityCheckModel).filter(QualityCheckModel.id == id).first()
    if not db_qc:
        raise HTTPException(status_code=404, detail="Quality Check not found")
    
    # Delete quality check record
    db.delete(db_qc)
    db.commit()
    # Generate audit log entry for deletion
    # Return success confirmation
    return {"message": "Quality Check deleted successfully"}

# Invoice Routes
@router.get("/invoices", response_model=InvoiceListResponse)
def list_invoices(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for invoices with PO joins
    query = db.query(InvoiceModel)
    if status:
        query = query.filter(InvoiceModel.status == status)
    if start_date:
        query = query.filter(InvoiceModel.issue_date >= start_date)
    if end_date:
        query = query.filter(InvoiceModel.issue_date <= end_date)
    
    invoices = query.offset(skip).limit(limit).all()
    total = query.count()
    # Apply any requested filters (status, date range)
    # Return paginated list of invoices
    return {"items": invoices, "total": total, "skip": skip, "limit": limit}

@router.post("/invoices", response_model=InvoiceResponse)
def create_invoice(
    invoice: InvoiceCreateRequest,
    db: Session = Depends(get_db)
):
    # Authenticate user and verify finance team role
    # Validate invoice data including PO reference
    po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == invoice.po_id).first()
    if not po:
        raise HTTPException(status_code=400, detail="Purchase Order not found")
    
    # Insert new invoice record into database
    db_invoice = InvoiceModel(**invoice.model_dump())
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    # Generate audit log entry for creation
    # Return created invoice record
    return db_invoice

@router.get("/invoices/{id}", response_model=InvoiceResponse)
def get_invoice(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and check RBAC permissions
    # Query database for invoice by ID with PO info
    invoice = db.query(InvoiceModel).filter(InvoiceModel.id == id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    # Return invoice details if found
    return invoice

@router.put("/invoices/{id}", response_model=InvoiceResponse)
def update_invoice(
    invoice: InvoiceUpdateRequest,
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify finance team role
    # Validate invoice update data
    # Query database for existing invoice
    db_invoice = db.query(InvoiceModel).filter(InvoiceModel.id == id).first()
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # Check PO exists if being updated
    if invoice.po_id and invoice.po_id != db_invoice.po_id:
        po = db.query(PurchaseOrderModel).filter(PurchaseOrderModel.id == invoice.po_id).first()
        if not po:
            raise HTTPException(status_code=400, detail="Purchase Order not found")
    
    # Update invoice record with new data
    for key, value in invoice.model_dump(exclude_unset=True).items():
        setattr(db_invoice, key, value)
    db_invoice.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_invoice)
    # Generate audit log entry for update
    # Return updated invoice record
    return db_invoice

@router.delete("/invoices/{id}", response_model=DeleteResponse)
def delete_invoice(
    id: int = Path(..., gt=0),
    db: Session = Depends(get_db)
):
    # Authenticate user and verify finance team role
    # Query database for existing invoice
    db_invoice = db.query(InvoiceModel).filter(InvoiceModel.id == id).first()
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # Delete invoice record
    db.delete(db_invoice)
    db.commit()
    # Generate audit log entry for deletion
    # Return success confirmation
    return {"message": "Invoice deleted successfully"}