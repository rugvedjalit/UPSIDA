from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
def login():
    return {"message": "login endpoint"}

@router.post("/refresh")
def refresh():
    return {"message": "refresh token endpoint"}
