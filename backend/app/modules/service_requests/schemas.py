from pydantic import BaseModel

class ServiceRequestCreate(BaseModel):
    investor_id: str
    plot_no: str
    request_type: str
    status: str
