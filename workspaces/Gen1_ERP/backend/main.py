from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from backend.database import engine, Base
from backend.routers.system_router import router as system_router
import os

app = FastAPI(title="My ERP", version="1.0.0")

# Create tables
Base.metadata.create_all(bind=engine)

# Create static directory if it doesn't exist
static_dir = "frontend/static"
os.makedirs(static_dir, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include routers
app.include_router(system_router, prefix="/api/system", tags=["system"])