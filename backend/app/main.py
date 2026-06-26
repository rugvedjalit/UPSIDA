from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from .database import get_db, engine
from . import models

from fastapi.middleware.cors import CORSMiddleware

# Ensure tables are created (already handled by seed.py, but good practice)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="UPSIDA Core API POC",
    description="Backend API for Chatbot, Voice Bot, and Dashboard analytics interacting with the UPSIDA POC Database.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Welcome to the UPSIDA Core API Service Portal",
        "endpoints": {
            "get_investors": "/investors",
            "get_investor_details": "/investors/{investor_id}",
            "get_plots": "/plots",
            "get_faqs": "/faqs"
        }
    }

@app.get("/investors")
def get_investors(db: Session = Depends(get_db)):
    investors = db.query(models.Investor).all()
    return investors

@app.get("/investors/{investor_id}")
def get_investor_details(investor_id: str, db: Session = Depends(get_db)):
    investor = db.query(models.Investor).filter(models.Investor.investor_id == investor_id).first()
    if not investor:
        raise HTTPException(status_code=404, detail="Investor not found")
        
    return {
        "investor_id": investor.investor_id,
        "company_name": investor.company_name,
        "owner_name": investor.owner_name,
        "phone": investor.phone,
        "email": investor.email,
        "city": investor.city,
        "industry_type": investor.industry_type,
        "pan_number": investor.pan_number,
        "gst_number": investor.gst_number,
        "created_at": investor.created_at,
        "applications": [
            {
                "application_id": app.application_id,
                "plot_no": app.plot_no,
                "application_date": app.application_date,
                "status": app.status,
                "pending_action": app.pending_action,
                "document_urls": app.document_urls,
                "reviewer_notes": app.reviewer_notes,
                "assigned_officer_id": app.assigned_officer_id,
                "created_at": app.created_at,
                "updated_at": app.updated_at
            } for app in investor.applications
        ],
        "leases": [
            {
                "lease_id": lease.lease_id,
                "plot_no": lease.plot_no,
                "lease_start": lease.lease_start,
                "lease_end": lease.lease_end,
                "status": lease.status,
                "monthly_billing_rate": lease.monthly_billing_rate,
                "security_deposit": lease.security_deposit,
                "agreement_file_url": lease.agreement_file_url,
                "created_at": lease.created_at
            } for lease in investor.leases
        ],
        "payments": [
            {
                "payment_id": pay.payment_id,
                "plot_no": pay.plot_no,
                "amount_due": pay.amount_due,
                "due_date": pay.due_date,
                "status": pay.status,
                "payment_type": pay.payment_type,
                "payment_link": pay.payment_link,
                "transaction_id": pay.transaction_id,
                "payment_method": pay.payment_method,
                "paid_at": pay.paid_at,
                "gateway_response": pay.gateway_response,
                "created_at": pay.created_at
            } for pay in investor.payments
        ],
        "complaints": [
            {
                "ticket_id": comp.ticket_id,
                "plot_no": comp.plot_no,
                "issue": comp.issue,
                "status": comp.status,
                "category": comp.category,
                "priority": comp.priority,
                "assigned_officer_id": comp.assigned_officer_id,
                "resolution_details": comp.resolution_details,
                "resolved_at": comp.resolved_at,
                "user_feedback_rating": comp.user_feedback_rating,
                "feedback_comment": comp.feedback_comment,
                "created_at": comp.created_at,
                "updated_at": comp.updated_at
            } for comp in investor.complaints
        ],
        "service_requests": [
            {
                "request_id": req.request_id,
                "plot_no": req.plot_no,
                "request_type": req.request_type,
                "status": req.status,
                "description": req.description,
                "supporting_documents": req.supporting_documents,
                "assigned_officer_id": req.assigned_officer_id,
                "work_order_status": req.work_order_status,
                "target_completion_date": req.target_completion_date,
                "completed_at": req.completed_at,
                "created_at": req.created_at,
                "updated_at": req.updated_at
            } for req in investor.service_requests
        ]
    }

@app.get("/plots")
def get_plots(db: Session = Depends(get_db)):
    plots = db.query(models.Plot).all()
    return plots

@app.get("/faqs")
def get_faqs(db: Session = Depends(get_db)):
    faqs = db.query(models.FAQ).all()
    return faqs

@app.get("/call-logs")
def get_call_logs(db: Session = Depends(get_db)):
    logs = db.query(models.CallLog).order_by(models.CallLog.initiated_at.desc()).all()
    return logs

@app.get("/campaigns")
def get_campaigns(db: Session = Depends(get_db)):
    campaigns = db.query(models.Campaign).all()
    results = []
    for camp in campaigns:
        results.append({
            "id": camp.id,
            "name": camp.name,
            "campaign_type": camp.campaign_type,
            "status": camp.status,
            "scheduled_start": camp.scheduled_start,
            "max_retries": camp.max_retries,
            "created_at": camp.created_at,
            "targets": [
                {
                    "id": target.id,
                    "phone_number": target.phone_number,
                    "account_no": target.account_no,
                    "csv_row_data": target.csv_row_data,
                    "attempts_count": target.attempts_count,
                    "call_status": target.call_status,
                    "last_call_id": target.last_call_id
                } for target in camp.targets
            ]
        })
    return results

@app.get("/notification-logs")
def get_notification_logs(db: Session = Depends(get_db)):
    logs = db.query(models.NotificationLog).order_by(models.NotificationLog.sent_at.desc()).all()
    return logs
