import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class Complaint(Base):
    __tablename__ = "complaints"
    ticket_id = Column(String, primary_key=True, index=True)
    investor_id = Column(String, ForeignKey("investors.investor_id"), nullable=False)
    plot_no = Column(String, ForeignKey("plots.plot_no"), nullable=False)
    issue = Column(String, nullable=False)
    status = Column(String, nullable=False)

    # Upgraded Fields
    category = Column(String(64), nullable=False, default="general")
    priority = Column(String(16), nullable=False, default="medium")
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolution_details = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    user_feedback_rating = Column(Integer, nullable=True)
    feedback_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    ticket_number = Column(String, unique=True, index=True, nullable=True)
    sub_category = Column(String, nullable=True)
    assigned_department = Column(String, nullable=True)
    expected_closure_date = Column(Date, nullable=True)

    # Relationships
    investor = relationship("Investor", back_populates="complaints")
    plot = relationship("Plot", back_populates="complaints")
    assigned_officer = relationship("User", back_populates="assigned_complaints")
    feedbacks = relationship("GrievanceFeedback", back_populates="complaint", cascade="all, delete-orphan")


class GrievanceFeedback(Base):
    __tablename__ = "grievance_feedback"
    id = Column(String, primary_key=True, index=True)
    complaint_id = Column(String, ForeignKey("complaints.ticket_id"), nullable=False)
    satisfaction_rating = Column(Integer, nullable=False)
    feedback_text = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    complaint = relationship("Complaint", back_populates="feedbacks")
