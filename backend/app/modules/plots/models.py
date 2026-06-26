import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class IndustrialArea(Base):
    __tablename__ = "industrial_areas"
    id = Column(String, primary_key=True, index=True)
    area_name = Column(String, nullable=False)
    location = Column(String, nullable=False)
    district = Column(String, nullable=False)
    total_plots = Column(Integer, nullable=True)
    infrastructure_details = Column(JSON, nullable=True)
    connectivity_info = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    plots = relationship("Plot", back_populates="industrial_area_rel")


class Plot(Base):
    __tablename__ = "plots"
    plot_id = Column(String, primary_key=True, index=True)
    plot_no = Column(String, unique=True, index=True, nullable=False)
    city = Column(String, nullable=False)
    industrial_area = Column(String, nullable=False)
    size_sq_m = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    price = Column(Float, nullable=False)

    # Upgraded Fields
    sector = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Upgraded Fields from PROJECT_PLAN.md
    plot_type = Column(String, nullable=True)  # industrial / commercial / warehouse
    base_rate = Column(Float, nullable=True)
    area_id = Column(String, ForeignKey("industrial_areas.id"), nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    industrial_area_rel = relationship("IndustrialArea", back_populates="plots")
    applications = relationship("Application", back_populates="plot")
    leases = relationship("Lease", back_populates="plot")
    payments = relationship("Payment", back_populates="plot")
    complaints = relationship("Complaint", back_populates="plot")
    service_requests = relationship("ServiceRequest", back_populates="plot")
