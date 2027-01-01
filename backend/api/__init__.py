"""API routes"""
from fastapi import APIRouter
from . import data, analysis, governance, dashboard, evidence

router = APIRouter()

# Include sub-routers
router.include_router(data.router, prefix="/data", tags=["data"])
router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
router.include_router(governance.router, prefix="/governance", tags=["governance"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])

router.include_router(evidence.router, prefix="/evidence", tags=["evidence"])
