from pydantic import BaseModel

class InvestorCreate(BaseModel):
    company_name: str
    owner_name: str
    phone: str
    email: str
    city: str
    industry_type: str

class InvestorResponse(InvestorCreate):
    investor_id: str
