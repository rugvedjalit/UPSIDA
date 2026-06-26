from sqlalchemy import Column, String, Boolean
from app.shared.base_model import Base

class FAQ(Base):
    __tablename__ = "faqs"
    faq_id = Column(String, primary_key=True, index=True)
    question = Column(String, nullable=False)
    answer = Column(String, nullable=False)

    # Upgraded Fields
    category = Column(String(64), nullable=False, default="general", index=True)
    is_active = Column(Boolean, default=True)
