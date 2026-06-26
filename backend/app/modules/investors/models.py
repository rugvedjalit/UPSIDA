import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class Investor(Base):
    __tablename__ = "investors"
    investor_id = Column(String, primary_key=True, index=True)
    company_name = Column(String, nullable=False)
    owner_name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, nullable=False)
    city = Column(String, nullable=False)
    industry_type = Column(String, nullable=False)

    # Upgraded Fields
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    pan_number = Column(String(10), nullable=True)
    gst_number = Column(String(15), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    investor_code = Column(String, unique=True, index=True, nullable=True)
    address = Column(Text, nullable=True)
    state = Column(String, nullable=True)
    pincode = Column(String, nullable=True)
    status = Column(String, default="active")
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="investors")
    applications = relationship("Application", back_populates="investor", cascade="all, delete-orphan")
    leases = relationship("Lease", back_populates="investor", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="investor", cascade="all, delete-orphan")
    complaints = relationship("Complaint", back_populates="investor", cascade="all, delete-orphan")
    service_requests = relationship("ServiceRequest", back_populates="investor", cascade="all, delete-orphan")
