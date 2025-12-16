from fastapi import APIRouter
from .procurement_srm_router import router as procurement_router

router = APIRouter()
router.include_router(procurement_router)
__all__ = ['router']