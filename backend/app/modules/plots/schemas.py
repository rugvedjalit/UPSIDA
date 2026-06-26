from pydantic import BaseModel

class PlotCreate(BaseModel):
    plot_no: str
    city: str
    industrial_area: str
    size_sq_m: float
    status: str
    price: float
