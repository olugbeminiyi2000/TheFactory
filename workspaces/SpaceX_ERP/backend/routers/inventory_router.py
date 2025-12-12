from fastapi import APIRouter, Depends, Path, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from jinja2 import Environment, FileSystemLoader
from ..database import get_db
from ..models.inventory_model import Product, Warehouse
from ..schemas.inventory_schema import ProductCreate, ProductUpdate, WarehouseCreate, WarehouseUpdate

router = APIRouter()
templates = Environment(loader=FileSystemLoader("frontend/templates"))

@router.get("/inventory/products", response_class=HTMLResponse)
async def product_list(request: Request, search: str = Query(None), db: Session = Depends(get_db)):
    if search:
        products = db.query(Product).filter(Product.name.contains(search)).all()
    else:
        products = db.query(Product).all()
    return templates.render_template("product_list.html", request=request, products=products)

@router.get("/inventory/products/{product_id}", response_class=HTMLResponse)
async def product_detail(request: Request, product_id: int = Path(...), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return templates.render_template("404.html", request=request)
    return templates.render_template("product_detail.html", request=request, product=product)

@router.post("/inventory/products", response_class=HTMLResponse)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return templates.render_template("product_detail.html", request=Request({"type": "http"}), product=new_product)

@router.put("/inventory/products/{product_id}", response_class=HTMLResponse)
async def update_product(product: ProductUpdate, product_id: int = Path(...), db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        return templates.render_template("404.html", request=Request({"type": "http"}))
    for key, value in product.model_dump().items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return templates.render_template("product_detail.html", request=Request({"type": "http"}), product=db_product)

@router.delete("/inventory/products/{product_id}", response_class=HTMLResponse)
async def delete_product(product_id: int = Path(...), db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return templates.render_template("404.html", request=Request({"type": "http"}))
    db.delete(product)
    db.commit()
    return templates.render_template("product_list.html", request=Request({"type": "http"}), products=db.query(Product).all())

@router.get("/inventory/products/form", response_class=HTMLResponse)
async def product_form(request: Request):
    return templates.render_template("product_form.html", request=request)

@router.get("/inventory/warehouses", response_class=HTMLResponse)
async def warehouse_list(request: Request, db: Session = Depends(get_db)):
    warehouses = db.query(Warehouse).all()
    return templates.render_template("warehouse_list.html", request=request, warehouses=warehouses)

@router.get("/inventory/warehouses/{warehouse_id}", response_class=HTMLResponse)
async def warehouse_detail(request: Request, warehouse_id: int = Path(...), db: Session = Depends(get_db)):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        return templates.render_template("404.html", request=request)
    return templates.render_template("warehouse_detail.html", request=request, warehouse=warehouse)

@router.post("/inventory/warehouses", response_class=HTMLResponse)
async def create_warehouse(warehouse: WarehouseCreate, db: Session = Depends(get_db)):
    new_warehouse = Warehouse(**warehouse.model_dump())
    db.add(new_warehouse)
    db.commit()
    db.refresh(new_warehouse)
    return templates.render_template("warehouse_detail.html", request=Request({"type": "http"}), warehouse=new_warehouse)

@router.put("/inventory/warehouses/{warehouse_id}", response_class=HTMLResponse)
async def update_warehouse(warehouse: WarehouseUpdate, warehouse_id: int = Path(...), db: Session = Depends(get_db)):
    db_warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not db_warehouse:
        return templates.render_template("404.html", request=Request({"type": "http"}))
    for key, value in warehouse.model_dump().items():
        setattr(db_warehouse, key, value)
    db.commit()
    db.refresh(db_warehouse)
    return templates.render_template("warehouse_detail.html", request=Request({"type": "http"}), warehouse=db_warehouse)

@router.delete("/inventory/warehouses/{warehouse_id}", response_class=HTMLResponse)
async def delete_warehouse(warehouse_id: int = Path(...), db: Session = Depends(get_db)):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        return templates.render_template("404.html", request=Request({"type": "http"}))
    db.delete(warehouse)
    db.commit()
    return templates.render_template("warehouse_list.html", request=Request({"type": "http"}), warehouses=db.query(Warehouse).all())

@router.get("/inventory/warehouses/form", response_class=HTMLResponse)
async def warehouse_form(request: Request):
    return templates.render_template("warehouse_form.html", request=request)