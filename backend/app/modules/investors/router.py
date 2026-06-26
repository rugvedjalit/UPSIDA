from fastapi import APIRouter

router = APIRouter(prefix="/investors", tags=["investors"])

@router.get("/")
def list_investors():
    return []

@router.get("/{id}")
def get_investor(id: str):
    return {}
