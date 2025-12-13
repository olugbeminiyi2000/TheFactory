from fastapi import FastAPI
from .database import engine, Base
from .routers import supply_chain_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="My ERP", version="1.0.0")

app.include_router(supply_chain_router.router, prefix="/api/supply-chain")