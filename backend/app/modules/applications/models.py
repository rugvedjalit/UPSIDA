import datetime
from sqlalchemy import Column, String, Integer, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class Application(Base):
    __tablename__ = "applications"
    application_id = Column(String, primary_key=True, index=True)
    investor_id = Column(String, ForeignKey("investors.investor_id"), nullable=False)
    plot_no = Column(String, ForeignKey("plots.plot_no"), nullable=False)
    application_date = Column(Date, nullable=False)
    status = Column(String, nullable=False)
    pending_action = Column(String, nullable=False)

    # Upgraded Fields
    document_urls = Column(JSON, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    application_number = Column(String, unique=True, index=True, nullable=True)
    application_type = Column(String, nullable=True)
    priority = Column(String, default="normal")
    deficiency_remarks = Column(Text, nullable=True)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_date = Column(DateTime, nullable=True)

    # Relationships
    investor = relationship("Investor", back_populates="applications")
    plot = relationship("Plot", back_populates="applications")
    assigned_officer = relationship("User", back_populates="assigned_applications", foreign_keys=[assigned_officer_id])
    approved_by_user = relationship("User", back_populates="approved_applications", foreign_keys=[approved_by])
