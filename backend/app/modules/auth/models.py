import datetime
from sqlalchemy import Column, String, Integer, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    role = Column(String(32), nullable=False, default="investor")  # 'admin', 'officer', 'investor'
    phone_number = Column(String(16), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    department = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    last_login = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships (Using string names to avoid circular imports)
    investors = relationship("Investor", back_populates="user")
    assigned_applications = relationship("Application", back_populates="assigned_officer", foreign_keys="Application.assigned_officer_id")
    approved_applications = relationship("Application", back_populates="approved_by_user", foreign_keys="Application.approved_by")
    assigned_complaints = relationship("Complaint", back_populates="assigned_officer")
    assigned_service_requests = relationship("ServiceRequest", back_populates="assigned_officer")
