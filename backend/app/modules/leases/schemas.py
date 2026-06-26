from pydantic import BaseModel
from datetime import date

class LeaseCreate(BaseModel):
    investor_id: str
    plot_no: str
    lease_start: date
    lease_end: date
    status: str
