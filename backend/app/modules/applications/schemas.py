from pydantic import BaseModel
from datetime import date

class ApplicationCreate(BaseModel):
    investor_id: str
    plot_no: str
    application_date: date
    status: str
    pending_action: str
