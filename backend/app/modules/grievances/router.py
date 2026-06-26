from fastapi import APIRouter

router = APIRouter(prefix="/grievances", tags=["grievances"])

@router.get("/")
def list_grievances():
    return []

@router.post("/")
def file_grievance():
    return {"message": "filed"}
