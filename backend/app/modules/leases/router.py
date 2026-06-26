from fastapi import APIRouter

router = APIRouter(prefix="/leases", tags=["leases"])

@router.get("/")
def list_leases():
    return []

@router.get("/{id}/dues")
def get_dues(id: str):
    return {"dues": 0}
