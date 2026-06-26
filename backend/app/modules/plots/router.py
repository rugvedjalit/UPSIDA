from fastapi import APIRouter

router = APIRouter(prefix="/plots", tags=["plots"])

@router.get("/")
def list_plots():
    return []

@router.get("/{id}")
def get_plot(id: str):
    return {}
