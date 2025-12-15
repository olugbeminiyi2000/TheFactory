from fastapi import FastAPI
from .database import engine, Base
from .routers import procurement_srm

app = FastAPI(title="My ERP", version="1.0.0")

Base.metadata.create_all(bind=engine)

app.include_router(procurement_srm.router, prefix="/api/procurement-srm")