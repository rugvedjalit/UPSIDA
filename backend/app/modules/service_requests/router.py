from fastapi import APIRouter

router = APIRouter(prefix="/service-requests", tags=["service-requests"])

@router.get("/")
def list_service_requests():
    return []

@router.post("/")
def create_service_request():
    return {"message": "created"}
