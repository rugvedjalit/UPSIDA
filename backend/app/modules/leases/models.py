import datetime
from sqlalchemy import Column, String, Integer, Float, Date, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class Lease(Base):
    __tablename__ = "leases"
    lease_id = Column(String, primary_key=True, index=True)
    investor_id = Column(String, ForeignKey("investors.investor_id"), nullable=False)
    plot_no = Column(String, ForeignKey("plots.plot_no"), nullable=False)
    lease_start = Column(Date, nullable=False)
    lease_end = Column(Date, nullable=False)
    status = Column(String, nullable=False)

    # Upgraded Fields
    monthly_billing_rate = Column(Float, nullable=False, default=0.0)
    security_deposit = Column(Float, nullable=False, default=0.0)
    agreement_file_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    lease_number = Column(String, unique=True, index=True, nullable=True)
    lease_tenure_years = Column(Integer, nullable=True)
    lease_type = Column(String, nullable=True)
    maintenance_charge = Column(Float, nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    investor = relationship("Investor", back_populates="leases")
    plot = relationship("Plot", back_populates="leases")
    lease_payments = relationship("LeasePayment", back_populates="lease", cascade="all, delete-orphan")


class LeasePayment(Base):
    __tablename__ = "lease_payments"
    id = Column(String, primary_key=True, index=True)
    lease_id = Column(String, ForeignKey("leases.lease_id"), nullable=False)
    billing_period = Column(String, nullable=False)
    due_date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    payment_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    outstanding_amount = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    lease = relationship("Lease", back_populates="lease_payments")


class Payment(Base):
    __tablename__ = "payments"
    payment_id = Column(String, primary_key=True, index=True)
    investor_id = Column(String, ForeignKey("investors.investor_id"), nullable=False)
    plot_no = Column(String, ForeignKey("plots.plot_no"), nullable=False)
    amount_due = Column(Float, nullable=False)
    due_date = Column(Date, nullable=True)
    status = Column(String, nullable=False)

    # Upgraded Fields
    payment_type = Column(String(32), nullable=False, default="lease_rent")  # 'lease_rent', 'maintenance', 'utility'
    payment_link = Column(String, nullable=True)
    transaction_id = Column(String(64), unique=True, index=True, nullable=True)
    payment_method = Column(String(32), nullable=True)  # 'upi', 'card', 'netbanking'
    paid_at = Column(DateTime, nullable=True)
    gateway_response = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    investor = relationship("Investor", back_populates="payments")
    plot = relationship("Plot", back_populates="payments")
