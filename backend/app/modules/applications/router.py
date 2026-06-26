from fastapi import APIRouter

router = APIRouter(prefix="/applications", tags=["applications"])

@router.get("/")
def list_applications():
    return []

@router.post("/")
def submit_application():
    return {"message": "submitted"}
