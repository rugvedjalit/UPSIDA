from pydantic import BaseModel

class GrievanceCreate(BaseModel):
    investor_id: str
    plot_no: str
    issue: str
