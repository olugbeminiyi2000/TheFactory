from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .routers.inventory_router import router as product_router
from .routers.inventory_router import router as warehouse_router
from .database import Base, get_db

app = FastAPI(title="My ERP", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# Initialize database
SQLALCHEMY_DATABASE_URL = "sqlite:///./my_erp.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(product_router, prefix="/inventory/products", tags=["products"])
app.include_router(warehouse_router, prefix="/inventory/warehouses", tags=["warehouses"])