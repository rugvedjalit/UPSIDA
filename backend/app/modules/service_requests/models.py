import datetime
from sqlalchemy import Column, String, Integer, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class ServiceRequest(Base):
    __tablename__ = "service_requests"
    request_id = Column(String, primary_key=True, index=True)
    investor_id = Column(String, ForeignKey("investors.investor_id"), nullable=False)
    plot_no = Column(String, ForeignKey("plots.plot_no"), nullable=False)
    request_type = Column(String, nullable=False)
    status = Column(String, nullable=False)

    # Upgraded Fields
    description = Column(Text, nullable=True)
    supporting_documents = Column(JSON, nullable=True)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    work_order_status = Column(String(64), nullable=True)  # 'pending', 'active', 'completed'
    target_completion_date = Column(Date, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    ticket_number = Column(String, unique=True, index=True, nullable=True)
    priority = Column(String, default="normal")
    assigned_department = Column(String, nullable=True)
    work_order_number = Column(String, nullable=True)
    lease_id = Column(String, ForeignKey("leases.lease_id"), nullable=True)

    # Relationships
    investor = relationship("Investor", back_populates="service_requests")
    plot = relationship("Plot", back_populates="service_requests")
    assigned_officer = relationship("User", back_populates="assigned_service_requests")
    lease_rel = relationship("Lease")
