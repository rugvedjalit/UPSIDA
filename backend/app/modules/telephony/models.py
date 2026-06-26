import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.shared.base_model import Base

class CallLog(Base):
    __tablename__ = "call_logs"
    id = Column(String(64), primary_key=True, index=True)  # SIP Call ID
    phone_number = Column(String(16), nullable=False, index=True)
    direction = Column(String(8), nullable=False)  # 'inbound', 'outbound'
    duration_seconds = Column(Integer, default=0)
    call_status = Column(String(32), nullable=False, index=True)  # 'connected', 'busy', 'no-answer'
    initiated_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    digits_pressed = Column(String(32), nullable=True)
    transcript_log = Column(Text, nullable=True)

    # Relationships
    campaign_targets = relationship("CampaignTarget", back_populates="last_call")


class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(String(64), primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    campaign_type = Column(String(64), nullable=False)  # 'due_reminder', 'survey'
    status = Column(String(32), nullable=False, default="pending", index=True)  # 'pending', 'active'
    scheduled_start = Column(DateTime, nullable=False)
    max_retries = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    targets = relationship("CampaignTarget", back_populates="campaign", cascade="all, delete-orphan")


class CampaignTarget(Base):
    __tablename__ = "campaign_targets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    campaign_id = Column(String(64), ForeignKey("campaigns.id"), nullable=False)
    phone_number = Column(String(16), nullable=False, index=True)
    account_no = Column(String(64), nullable=True)
    csv_row_data = Column(JSON, nullable=True)
    attempts_count = Column(Integer, default=0)
    call_status = Column(String(32), default="queued", index=True)  # 'queued', 'ringing', 'completed'
    last_call_id = Column(String(64), ForeignKey("call_logs.id"), nullable=True)

    # Relationships
    campaign = relationship("Campaign", back_populates="targets")
    last_call = relationship("CallLog", back_populates="campaign_targets")


class NotificationLog(Base):
    __tablename__ = "notification_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient = Column(String(120), nullable=False, index=True)
    channel = Column(String(16), nullable=False)  # 'sms', 'email', 'whatsapp'
    message_content = Column(Text, nullable=False)
    delivery_status = Column(String(32), nullable=False, default="sent")
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)
