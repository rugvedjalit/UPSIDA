import os
import sys
from datetime import datetime, date, timedelta
import psycopg2
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import models and Base
from app.database import Base, DATABASE_URL
from app.models import (
    User, IndustrialArea, Investor, Plot, Application, Lease, LeasePayment, 
    Payment, Complaint, GrievanceFeedback, ServiceRequest, FAQ, CallLog, 
    Campaign, CampaignTarget, NotificationLog
)

DB_HOST = "/var/run/postgresql"
DB_PORT = 5435
DB_USER = "postgres"
DB_NAME = "upsida"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None

def create_database_if_not_exists():
    print(f"Connecting to default database 'postgres' on port {DB_PORT} to check for database '{DB_NAME}'...")
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=DB_USER,
            host=DB_HOST,
            port=DB_PORT
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_NAME}'")
        exists = cursor.fetchone()
        
        if not exists:
            print(f"Database '{DB_NAME}' does not exist. Creating...")
            cursor.execute(f"CREATE DATABASE {DB_NAME}")
            print(f"Database '{DB_NAME}' created successfully.")
        else:
            print(f"Database '{DB_NAME}' already exists.")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error checking/creating database: {e}", file=sys.stderr)
        sys.exit(1)

# Raw Mock Data (Upgraded according to DB_Comparison.md & PROJECT_PLAN.md)

MOCK_USERS = [
    {
        "username": "officer_1",
        "email": "officer1@upsida.co.in",
        "password_hash": "pbkdf2:sha256:260000$officer_hashed_pwd",
        "role": "officer",
        "phone_number": "9999888877",
        "is_active": True,
        "department": "Allotment & Lease Cell",
        "full_name": "Amit Kumar"
    },
    {
        "username": "rajesh_inv",
        "email": "rajesh@abc.com",
        "password_hash": "pbkdf2:sha256:260000$investor_hashed_pwd1",
        "role": "investor",
        "phone_number": "9876543210",
        "is_active": True,
        "department": "Executive",
        "full_name": "Rajesh Sharma"
    },
    {
        "username": "amit_inv",
        "email": "amit@greentech.com",
        "password_hash": "pbkdf2:sha256:260000$investor_hashed_pwd2",
        "role": "investor",
        "phone_number": "9876543211",
        "is_active": True,
        "department": "Operations",
        "full_name": "Amit Verma"
    },
    {
        "username": "neha_inv",
        "email": "neha@sunrise.com",
        "password_hash": "pbkdf2:sha256:260000$investor_hashed_pwd3",
        "role": "investor",
        "phone_number": "9876543212",
        "is_active": True,
        "department": "Operations",
        "full_name": "Neha Singh"
    },
    {
        "username": "vikram_inv",
        "email": "vikram@agrofoods.com",
        "password_hash": "pbkdf2:sha256:260000$investor_hashed_pwd4",
        "role": "investor",
        "phone_number": "9876543213",
        "is_active": True,
        "department": "Executive",
        "full_name": "Vikram Gupta"
    }
]

MOCK_INDUSTRIAL_AREAS = [
    {
        "id": "ia_001",
        "area_name": "Kanpur Industrial Area",
        "location": "Chakeri",
        "district": "Kanpur Nagar",
        "total_plots": 240,
        "infrastructure_details": {"roads": "4-lane asphalt", "power": "220KV substation", "water": "Dedicated supply line"},
        "connectivity_info": {"highway": "NH-19 (2km)", "railway": "Kanpur Central (12km)", "airport": "Chakeri Airport (5km)"}
    },
    {
        "id": "ia_002",
        "area_name": "Noida Industrial Area",
        "location": "Sector 63",
        "district": "Gautam Buddha Nagar",
        "total_plots": 580,
        "infrastructure_details": {"roads": "6-lane concrete", "power": "400KV dedicated grid", "water": "Ganga water line"},
        "connectivity_info": {"highway": "Yamuna Expressway (5km)", "railway": "Ghaziabad Junction (10km)", "airport": "IGI Airport Delhi (38km)"}
    },
    {
        "id": "ia_003",
        "area_name": "Lucknow Industrial Area",
        "location": "Amausi",
        "district": "Lucknow",
        "total_plots": 150,
        "infrastructure_details": {"roads": "2-lane asphalt", "power": "110KV local station", "water": "Tubewell grid"},
        "connectivity_info": {"highway": "NH-27 (1km)", "railway": "Amausi station (2km)", "airport": "CCS Airport Lucknow (3km)"}
    },
    {
        "id": "ia_004",
        "area_name": "Prayagraj Industrial Area",
        "location": "Naini",
        "district": "Prayagraj",
        "total_plots": 190,
        "infrastructure_details": {"roads": "2-lane concrete", "power": "132KV station", "water": "Municipal industrial grid"},
        "connectivity_info": {"highway": "NH-30 (3km)", "railway": "Naini Junction (4km)", "airport": "Bamrauli Airport (18km)"}
    }
]

MOCK_INVESTORS = [
  {
    "investor_id": "INV001",
    "company_name": "ABC Manufacturing Pvt Ltd",
    "owner_name": "Rajesh Sharma",
    "phone": "9876543210",
    "email": "rajesh@abc.com",
    "city": "Kanpur",
    "industry_type": "Automobile",
    "pan_number": "ABCPS8420A",
    "gst_number": "09ABCPS8420A1Z5",
    "investor_code": "INV-CODE-001",
    "address": "12/45 Civil Lines",
    "state": "Uttar Pradesh",
    "pincode": "208001",
    "status": "active"
  },
  {
    "investor_id": "INV002",
    "company_name": "GreenTech Industries",
    "owner_name": "Amit Verma",
    "phone": "9876543211",
    "email": "amit@greentech.com",
    "city": "Noida",
    "industry_type": "Electronics",
    "pan_number": "AMIPV9510C",
    "gst_number": "09AMIPV9510C1Z7",
    "investor_code": "INV-CODE-002",
    "address": "Sector 62, block D, Plot 14",
    "state": "Uttar Pradesh",
    "pincode": "201301",
    "status": "active"
  },
  {
    "investor_id": "INV003",
    "company_name": "Sunrise Textiles",
    "owner_name": "Neha Singh",
    "phone": "9876543212",
    "email": "neha@sunrise.com",
    "city": "Lucknow",
    "industry_type": "Textile",
    "pan_number": "NEHAS1047B",
    "gst_number": "09NEHAS1047B1Z9",
    "investor_code": "INV-CODE-003",
    "address": "Amausi Industrial Road, Lane 4",
    "state": "Uttar Pradesh",
    "pincode": "226008",
    "status": "active"
  },
  {
    "investor_id": "INV004",
    "company_name": "Agro Foods Pvt Ltd",
    "owner_name": "Vikram Gupta",
    "phone": "9876543213",
    "email": "vikram@agrofoods.com",
    "city": "Prayagraj",
    "industry_type": "Food Processing",
    "pan_number": "VIKRG2231E",
    "gst_number": "09VIKRG2231E1Z0",
    "investor_code": "INV-CODE-004",
    "address": "Naini Industrial Estate, Block G",
    "state": "Uttar Pradesh",
    "pincode": "211008",
    "status": "active"
  }
]

MOCK_PLOTS = [
  {
    "plot_id": "PLT001",
    "plot_no": "A-101",
    "city": "Kanpur",
    "industrial_area": "Kanpur Industrial Area",
    "size_sq_m": 5000,
    "status": "Available",
    "price": 2500000,
    "sector": "Sector-3A",
    "plot_type": "industrial",
    "base_rate": 500.0,
    "area_id": "ia_001"
  },
  {
    "plot_id": "PLT002",
    "plot_no": "B-202",
    "city": "Noida",
    "industrial_area": "Noida Industrial Area",
    "size_sq_m": 3000,
    "status": "Allotted",
    "price": 1800000,
    "sector": "Sector-12",
    "plot_type": "commercial",
    "base_rate": 600.0,
    "area_id": "ia_002"
  },
  {
    "plot_id": "PLT003",
    "plot_no": "C-303",
    "city": "Lucknow",
    "industrial_area": "Lucknow Industrial Area",
    "size_sq_m": 4000,
    "status": "Available",
    "price": 2200000,
    "sector": "Sector-5",
    "plot_type": "warehouse",
    "base_rate": 550.0,
    "area_id": "ia_003"
  },
  {
    "plot_id": "PLT004",
    "plot_no": "D-404",
    "city": "Prayagraj",
    "industrial_area": "Prayagraj Industrial Area",
    "size_sq_m": 3500,
    "status": "Allotted",
    "price": 2000000,
    "sector": "Sector-1",
    "plot_type": "industrial",
    "base_rate": 571.4,
    "area_id": "ia_004"
  }
]

MOCK_APPLICATIONS = [
  {
    "application_id": "APP123",
    "investor_id": "INV001",
    "plot_no": "A-101",
    "application_date": "2025-06-01",
    "status": "Under Review",
    "pending_action": "Document Verification",
    "document_urls": ["https://upsida.co.in/docs/inv001_identity.pdf", "https://upsida.co.in/docs/inv001_project_report.pdf"],
    "reviewer_notes": "Awaiting clear copy of land use certification from applicant.",
    "application_number": "APP-2025-001",
    "application_type": "new_allotment",
    "priority": "normal",
    "deficiency_remarks": "Zoning clearance pending verification.",
    "approved_by": None,
    "approved_date": None
  },
  {
    "application_id": "APP456",
    "investor_id": "INV002",
    "plot_no": "B-202",
    "application_date": "2025-05-10",
    "status": "Approved",
    "pending_action": "Payment Pending",
    "document_urls": ["https://upsida.co.in/docs/inv002_identity.pdf", "https://upsida.co.in/docs/inv002_noc.pdf"],
    "reviewer_notes": "All documents verified. Payment instruction sheet forwarded.",
    "application_number": "APP-2025-002",
    "application_type": "new_allotment",
    "priority": "high",
    "deficiency_remarks": "None",
    "approved_by": 1,
    "approved_date": datetime.utcnow() - timedelta(days=10)
  },
  {
    "application_id": "APP789",
    "investor_id": "INV003",
    "plot_no": "C-303",
    "application_date": "2025-04-15",
    "status": "Rejected",
    "pending_action": "None",
    "document_urls": ["https://upsida.co.in/docs/inv003_identity.pdf"],
    "reviewer_notes": "Application rejected due to mismatch in proposed industry zoning guidelines.",
    "application_number": "APP-2025-003",
    "application_type": "new_allotment",
    "priority": "normal",
    "deficiency_remarks": "Mismatch in proposed industry guidelines.",
    "approved_by": None,
    "approved_date": None
  },
  {
    "application_id": "APP999",
    "investor_id": "INV004",
    "plot_no": "D-404",
    "application_date": "2025-06-20",
    "status": "Approved",
    "pending_action": "Lease Agreement Pending",
    "document_urls": ["https://upsida.co.in/docs/inv004_identity.pdf", "https://upsida.co.in/docs/inv004_incorporation.pdf"],
    "reviewer_notes": "Board approved allotment on 2025-06-18. Forwarded to lease cell.",
    "application_number": "APP-2025-004",
    "application_type": "new_allotment",
    "priority": "normal",
    "deficiency_remarks": "None",
    "approved_by": 1,
    "approved_date": datetime.utcnow() - timedelta(days=5)
  }
]

MOCK_LEASES = [
  {
    "lease_id": "LEASE001",
    "investor_id": "INV002",
    "plot_no": "B-202",
    "lease_start": "2023-01-01",
    "lease_end": "2033-01-01",
    "status": "Active",
    "monthly_billing_rate": 15000.00,
    "security_deposit": 45000.00,
    "agreement_file_url": "https://upsida.co.in/agreements/lease_001.pdf",
    "lease_number": "LSE-2023-001",
    "lease_tenure_years": 10,
    "lease_type": "standard",
    "maintenance_charge": 1500.00
  },
  {
    "lease_id": "LEASE002",
    "investor_id": "INV004",
    "plot_no": "D-404",
    "lease_start": "2024-01-01",
    "lease_end": "2034-01-01",
    "status": "Active",
    "monthly_billing_rate": 18000.00,
    "security_deposit": 54000.00,
    "agreement_file_url": "https://upsida.co.in/agreements/lease_002.pdf",
    "lease_number": "LSE-2024-002",
    "lease_tenure_years": 10,
    "lease_type": "standard",
    "maintenance_charge": 1800.00
  },
  {
    "lease_id": "LEASE003",
    "investor_id": "INV001",
    "plot_no": "A-101",
    "lease_start": "2022-01-01",
    "lease_end": "2032-01-01",
    "status": "Renewal Due",
    "monthly_billing_rate": 25000.00,
    "security_deposit": 75000.00,
    "agreement_file_url": "https://upsida.co.in/agreements/lease_003.pdf",
    "lease_number": "LSE-2022-003",
    "lease_tenure_years": 10,
    "lease_type": "standard",
    "maintenance_charge": 2500.00
  },
  {
    "lease_id": "LEASE004",
    "investor_id": "INV003",
    "plot_no": "C-303",
    "lease_start": "2021-01-01",
    "lease_end": "2031-01-01",
    "status": "Expired",
    "monthly_billing_rate": 20000.00,
    "security_deposit": 60000.00,
    "agreement_file_url": "https://upsida.co.in/agreements/lease_004.pdf",
    "lease_number": "LSE-2021-004",
    "lease_tenure_years": 10,
    "lease_type": "standard",
    "maintenance_charge": 2000.00
  }
]

MOCK_LEASE_PAYMENTS = [
    {
        "id": "lp_001",
        "lease_id": "LEASE001",
        "billing_period": "Q1-2026",
        "due_date": parse_date("2026-03-31"),
        "amount": 45000.0,
        "payment_type": "lease_rent",
        "status": "paid",
        "outstanding_amount": 0.0
    },
    {
        "id": "lp_002",
        "lease_id": "LEASE002",
        "billing_period": "Q2-2026",
        "due_date": parse_date("2026-06-30"),
        "amount": 54000.0,
        "payment_type": "lease_rent",
        "status": "pending",
        "outstanding_amount": 54000.0
    }
]

MOCK_PAYMENTS = [
  {
    "payment_id": "PAY001",
    "investor_id": "INV002",
    "plot_no": "B-202",
    "amount_due": 25000,
    "due_date": "2026-07-30",
    "status": "Pending",
    "payment_type": "lease_rent",
    "payment_link": "https://upsida.co.in/payment/gateway/PAY001",
    "transaction_id": None,
    "payment_method": None,
    "paid_at": None,
    "gateway_response": None
  },
  {
    "payment_id": "PAY002",
    "investor_id": "INV004",
    "plot_no": "D-404",
    "amount_due": 18000,
    "due_date": "2026-08-10",
    "status": "Pending",
    "payment_type": "maintenance",
    "payment_link": "https://upsida.co.in/payment/gateway/PAY002",
    "transaction_id": None,
    "payment_method": None,
    "paid_at": None,
    "gateway_response": None
  },
  {
    "payment_id": "PAY003",
    "investor_id": "INV001",
    "plot_no": "A-101",
    "amount_due": 0,
    "due_date": None,
    "status": "Paid",
    "payment_type": "lease_rent",
    "payment_link": "https://upsida.co.in/payment/gateway/PAY003",
    "transaction_id": "TXN_774120349281",
    "payment_method": "upi",
    "paid_at": datetime.utcnow() - timedelta(days=15),
    "gateway_response": {"gateway": "Razorpay", "bank_reference": "REF_998877", "status": "success"}
  },
  {
    "payment_id": "PAY004",
    "investor_id": "INV003",
    "plot_no": "C-303",
    "amount_due": 10000,
    "due_date": "2026-06-01",
    "status": "Overdue",
    "payment_type": "utility",
    "payment_link": "https://upsida.co.in/payment/gateway/PAY004",
    "transaction_id": None,
    "payment_method": None,
    "paid_at": None,
    "gateway_response": None
  }
]

MOCK_COMPLAINTS = [
  {
    "ticket_id": "CMP1001",
    "investor_id": "INV002",
    "plot_no": "B-202",
    "issue": "Road damaged near front entrance block due to pipeline installation.",
    "status": "In Progress",
    "category": "road",
    "priority": "medium",
    "resolution_details": "Road leveling team dispatched; material supply delayed but expected tomorrow.",
    "ticket_number": "TKT-2026-001",
    "sub_category": "road_potholes",
    "assigned_department": "Engineering Department",
    "expected_closure_date": date.today() + timedelta(days=7)
  },
  {
    "ticket_id": "CMP1002",
    "investor_id": "INV001",
    "plot_no": "A-101",
    "issue": "Water supply pressure is extremely low since last week.",
    "status": "Open",
    "category": "water",
    "priority": "high",
    "resolution_details": None,
    "ticket_number": "TKT-2026-002",
    "sub_category": "low_water_pressure",
    "assigned_department": "Water Works Cell",
    "expected_closure_date": date.today() + timedelta(days=3)
  },
  {
    "ticket_id": "CMP1003",
    "investor_id": "INV003",
    "plot_no": "C-303",
    "issue": "Drainage blockage near sector chamber causing overflow during rains.",
    "status": "Resolved",
    "category": "drainage",
    "priority": "high",
    "resolution_details": "Sanitation team cleared blockages in the sector pipeline main chamber.",
    "resolved_at": datetime.utcnow() - timedelta(days=5),
    "user_feedback_rating": 5,
    "feedback_comment": "Thank you for the quick and prompt resolution!",
    "ticket_number": "TKT-2026-003",
    "sub_category": "drain_blockage",
    "assigned_department": "Sanitation Cell",
    "expected_closure_date": date.today() - timedelta(days=5)
  },
  {
    "ticket_id": "CMP1004",
    "investor_id": "INV004",
    "plot_no": "D-404",
    "issue": "Frequent power outages during night shifts.",
    "status": "Assigned",
    "category": "power",
    "priority": "medium",
    "resolution_details": "Re-routed ticket to electrical substation team for grid inspection.",
    "ticket_number": "TKT-2026-004",
    "sub_category": "grid_outage",
    "assigned_department": "Electrical Division",
    "expected_closure_date": date.today() + timedelta(days=5)
  }
]

MOCK_GRIEVANCE_FEEDBACK = [
    {
        "id": "gf_001",
        "complaint_id": "CMP1003",
        "satisfaction_rating": 5,
        "feedback_text": "Excellent resolution. The blockage was cleared very fast.",
        "submitted_at": datetime.utcnow() - timedelta(days=5)
    }
]

MOCK_SERVICE_REQUESTS = [
  {
    "request_id": "SR1001",
    "investor_id": "INV002",
    "plot_no": "B-202",
    "request_type": "Street Light Repair",
    "status": "Assigned",
    "description": "Request for installing double bulb LED light post in corner path.",
    "supporting_documents": [],
    "work_order_status": "active",
    "target_completion_date": date.today() + timedelta(days=10),
    "ticket_number": "SR-2026-001",
    "priority": "normal",
    "assigned_department": "Electrical Division",
    "work_order_number": "WO-9981",
    "lease_id": "LEASE001"
  },
  {
    "request_id": "SR1002",
    "investor_id": "INV001",
    "plot_no": "A-101",
    "request_type": "Lease Certificate",
    "status": "Completed",
    "description": "Issuance of duplicate lease certificate for bank credit review.",
    "supporting_documents": ["https://upsida.co.in/docs/sr1002_bank_req.pdf"],
    "work_order_status": "completed",
    "target_completion_date": date.today() - timedelta(days=2),
    "completed_at": datetime.utcnow() - timedelta(days=2),
    "ticket_number": "SR-2026-002",
    "priority": "high",
    "assigned_department": "Lease Cell",
    "work_order_number": "WO-9982",
    "lease_id": "LEASE003"
  },
  {
    "request_id": "SR1003",
    "investor_id": "INV003",
    "plot_no": "C-303",
    "request_type": "Ownership Update",
    "status": "Pending",
    "description": "Transfer of company registration update records following merger.",
    "supporting_documents": ["https://upsida.co.in/docs/sr1003_merger_deed.pdf", "https://upsida.co.in/docs/sr1003_board_res.pdf"],
    "work_order_status": "pending",
    "target_completion_date": date.today() + timedelta(days=20),
    "ticket_number": "SR-2026-003",
    "priority": "normal",
    "assigned_department": "Allotment Cell",
    "work_order_number": "WO-9983",
    "lease_id": "LEASE004"
  },
  {
    "request_id": "SR1004",
    "investor_id": "INV004",
    "plot_no": "D-404",
    "request_type": "NOC Copy",
    "status": "In Progress",
    "description": "Copy of pollution control board NOC record from digital archive.",
    "supporting_documents": [],
    "work_order_status": "active",
    "target_completion_date": date.today() + timedelta(days=5),
    "ticket_number": "SR-2026-004",
    "priority": "normal",
    "assigned_department": "Environment Division",
    "work_order_number": "WO-9984",
    "lease_id": "LEASE002"
  }
]

MOCK_FAQS = [
  {
    "faq_id": "FAQ001",
    "question": "How do I apply for an industrial plot?",
    "answer": "Register on the UPSIDA portal, submit the application form, upload mandatory ID and project profiles, and complete the gateway payment.",
    "category": "allotment",
    "is_active": True
  },
  {
    "faq_id": "FAQ002",
    "question": "How can I track my application?",
    "answer": "Navigate to the portal search dashboard and enter your unique Application Number (e.g. APP123) to view review logs and assigned officers.",
    "category": "allotment",
    "is_active": True
  },
  {
    "faq_id": "FAQ003",
    "question": "How do I renew my lease?",
    "answer": "Submit a lease renewal request online at least 3 months prior to lease expiry. You will need to upload your original agreement and clear any outstanding dues.",
    "category": "lease",
    "is_active": True
  },
  {
    "faq_id": "FAQ004",
    "question": "How do I register a complaint?",
    "answer": "Log into the portal, click 'Complaints', describe the issue (drainage, roads, water, power), set a priority level, and submit to generate a ticket ID.",
    "category": "complaints",
    "is_active": True
  }
]

MOCK_CALL_LOGS = [
    {
        "id": "call_001",
        "phone_number": "9876543211",
        "direction": "outbound",
        "duration_seconds": 45,
        "call_status": "connected",
        "initiated_at": datetime.utcnow() - timedelta(hours=2),
        "completed_at": datetime.utcnow() - timedelta(hours=2) + timedelta(seconds=45),
        "digits_pressed": "1",
        "transcript_log": "[Agent]: Hello, is this Amit Verma from GreenTech Industries? [Customer]: Yes, speaking. [Agent]: This is Virtual Vaani, your UPSIDA digital assistant. We wanted to remind you that a lease rent payment of Rs. 25,000 is pending for plot B-202, due on July 30. [Customer]: Thanks, I am aware, I will pay tonight via the short link. [Agent]: Excellent. Thank you for your time."
    },
    {
        "id": "call_002",
        "phone_number": "9876543210",
        "direction": "inbound",
        "duration_seconds": 30,
        "call_status": "connected",
        "initiated_at": datetime.utcnow() - timedelta(hours=1),
        "completed_at": datetime.utcnow() - timedelta(hours=1) + timedelta(seconds=30),
        "digits_pressed": "2",
        "transcript_log": "[Customer]: Hello, I want to check the status of my water supply complaint for Plot A-101. [Agent]: Hello Rajesh Sharma, your complaint CMP1002 is currently Open. It has been assigned to the water maintenance officer. [Customer]: OK, please make it fast. [Agent]: Yes, we have escalated this. Thank you."
    },
    {
        "id": "call_003",
        "phone_number": "9876543213",
        "direction": "outbound",
        "duration_seconds": 0,
        "call_status": "no-answer",
        "initiated_at": datetime.utcnow() - timedelta(hours=3),
        "completed_at": None,
        "digits_pressed": None,
        "transcript_log": None
    }
]

MOCK_CAMPAIGNS = [
    {
        "id": "camp_001",
        "name": "July Rent Due Reminder Campaign",
        "campaign_type": "due_reminder",
        "status": "active",
        "scheduled_start": datetime.utcnow() - timedelta(hours=4),
        "max_retries": 3
    },
    {
        "id": "camp_002",
        "name": "Industrial Area Facility Satisfaction Survey",
        "campaign_type": "survey",
        "status": "pending",
        "scheduled_start": datetime.utcnow() + timedelta(days=1),
        "max_retries": 3
    }
]

MOCK_NOTIFICATION_LOGS = [
    {
        "recipient": "amit@greentech.com",
        "channel": "email",
        "message_content": "Dear Amit Verma, your lease payment of Rs. 25,000 for Plot B-202 is due on 2026-07-30. Please pay online via https://upsida.co.in/payment/gateway/PAY001",
        "delivery_status": "sent",
        "sent_at": datetime.utcnow() - timedelta(hours=2)
    },
    {
        "recipient": "9876543211",
        "channel": "sms",
        "message_content": "Dear Amit, your lease payment of Rs. 25,000 for Plot B-202 is due on 2026-07-30. Please complete it today. Team UPSIDA",
        "delivery_status": "delivered",
        "sent_at": datetime.utcnow() - timedelta(hours=2)
    },
    {
        "recipient": "rajesh@abc.com",
        "channel": "email",
        "message_content": "Your complaint regarding Water supply pressure on Plot A-101 has been registered with Ticket ID CMP1002. Team UPSIDA",
        "delivery_status": "sent",
        "sent_at": datetime.utcnow() - timedelta(hours=1)
    }
]

MOCK_CAMPAIGNS_TARGETS = [
    {
        "campaign_id": "camp_001",
        "phone_number": "9876543211",
        "account_no": "INV002",
        "attempts_count": 1,
        "call_status": "completed",
        "last_call_id": "call_001",
        "csv_row_data": {"company": "GreenTech Industries", "owner": "Amit Verma", "amount_due": 25000, "plot_no": "B-202"}
    },
    {
        "campaign_id": "camp_001",
        "phone_number": "9876543213",
        "account_no": "INV004",
        "attempts_count": 1,
        "call_status": "failed",
        "last_call_id": "call_003",
        "csv_row_data": {"company": "Agro Foods Pvt Ltd", "owner": "Vikram Gupta", "amount_due": 18000, "plot_no": "D-404"}
    }
]

def seed_database():
    create_database_if_not_exists()
    
    print(f"Connecting to database via SQLAlchemy: {DATABASE_URL}...")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        print("Re-creating all database tables...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("Tables re-created successfully.")
        
        # 1. Seed Users table
        print("Seeding Users...")
        user_objects = {}
        for user_data in MOCK_USERS:
            user = User(**user_data)
            db.add(user)
            user_objects[user_data["username"]] = user
        
        # Flush so users get generated IDs
        db.flush()
        
        # Store officer_id for routing assignments
        officer_id = user_objects["officer_1"].id
        print(f"Officer User 'officer_1' created with ID: {officer_id}")

        # 2. Seed Industrial Areas
        print("Seeding Industrial Areas...")
        for area in MOCK_INDUSTRIAL_AREAS:
            db.add(IndustrialArea(**area))

        db.flush()

        # 3. Seed FAQs
        print("Seeding FAQs...")
        for faq in MOCK_FAQS:
            db.add(FAQ(**faq))
            
        # 4. Seed Plots
        print("Seeding Plots...")
        for plot in MOCK_PLOTS:
            db.add(Plot(**plot))
            
        # 5. Seed Investors (linking to users table)
        print("Seeding Investors...")
        for inv_data in MOCK_INVESTORS:
            username_map = {
                "INV001": "rajesh_inv",
                "INV002": "amit_inv",
                "INV003": "neha_inv",
                "INV004": "vikram_inv"
            }
            inv_username = username_map.get(inv_data["investor_id"])
            user_id = user_objects[inv_username].id if inv_username else None
            
            db.add(Investor(
                investor_id=inv_data["investor_id"],
                company_name=inv_data["company_name"],
                owner_name=inv_data["owner_name"],
                phone=inv_data["phone"],
                email=inv_data["email"],
                city=inv_data["city"],
                industry_type=inv_data["industry_type"],
                pan_number=inv_data["pan_number"],
                gst_number=inv_data["gst_number"],
                investor_code=inv_data["investor_code"],
                address=inv_data["address"],
                state=inv_data["state"],
                pincode=inv_data["pincode"],
                status=inv_data["status"],
                user_id=user_id
            ))
            
        db.flush()

        # 6. Seed Applications
        print("Seeding Applications...")
        for app in MOCK_APPLICATIONS:
            approved_by_id = officer_id if app["approved_by"] else None
            db.add(Application(
                application_id=app["application_id"],
                investor_id=app["investor_id"],
                plot_no=app["plot_no"],
                application_date=parse_date(app["application_date"]),
                status=app["status"],
                pending_action=app["pending_action"],
                document_urls=app["document_urls"],
                reviewer_notes=app["reviewer_notes"],
                assigned_officer_id=officer_id,
                application_number=app["application_number"],
                application_type=app["application_type"],
                priority=app["priority"],
                deficiency_remarks=app["deficiency_remarks"],
                approved_by=approved_by_id,
                approved_date=app["approved_date"]
            ))
            
        # 7. Seed Leases
        print("Seeding Leases...")
        for lease in MOCK_LEASES:
            db.add(Lease(
                lease_id=lease["lease_id"],
                investor_id=lease["investor_id"],
                plot_no=lease["plot_no"],
                lease_start=parse_date(lease["lease_start"]),
                lease_end=parse_date(lease["lease_end"]),
                status=lease["status"],
                monthly_billing_rate=lease["monthly_billing_rate"],
                security_deposit=lease["security_deposit"],
                agreement_file_url=lease["agreement_file_url"],
                lease_number=lease["lease_number"],
                lease_tenure_years=lease["lease_tenure_years"],
                lease_type=lease["lease_type"],
                maintenance_charge=lease["maintenance_charge"]
            ))
            
        db.flush()

        # 8. Seed Lease Payments
        print("Seeding Lease Payments...")
        for lp in MOCK_LEASE_PAYMENTS:
            db.add(LeasePayment(**lp))

        # 9. Seed Payments
        print("Seeding Payments...")
        for pay in MOCK_PAYMENTS:
            db.add(Payment(
                payment_id=pay["payment_id"],
                investor_id=pay["investor_id"],
                plot_no=pay["plot_no"],
                amount_due=pay["amount_due"],
                due_date=parse_date(pay["due_date"]),
                status=pay["status"],
                payment_type=pay["payment_type"],
                payment_link=pay["payment_link"],
                transaction_id=pay["transaction_id"],
                payment_method=pay["payment_method"],
                paid_at=pay["paid_at"],
                gateway_response=pay["gateway_response"]
            ))
            
        # 10. Seed Complaints
        print("Seeding Complaints...")
        for comp in MOCK_COMPLAINTS:
            db.add(Complaint(
                ticket_id=comp["ticket_id"],
                investor_id=comp["investor_id"],
                plot_no=comp["plot_no"],
                issue=comp["issue"],
                status=comp["status"],
                category=comp["category"],
                priority=comp["priority"],
                assigned_officer_id=officer_id,
                resolution_details=comp["resolution_details"],
                resolved_at=comp.get("resolved_at"),
                user_feedback_rating=comp.get("user_feedback_rating"),
                feedback_comment=comp.get("feedback_comment"),
                ticket_number=comp["ticket_number"],
                sub_category=comp["sub_category"],
                assigned_department=comp["assigned_department"],
                expected_closure_date=comp["expected_closure_date"]
            ))
            
        db.flush()

        # 11. Seed Grievance Feedback
        print("Seeding Grievance Feedback...")
        for gf in MOCK_GRIEVANCE_FEEDBACK:
            db.add(GrievanceFeedback(**gf))

        # 12. Seed Service Requests
        print("Seeding Service Requests...")
        for req in MOCK_SERVICE_REQUESTS:
            db.add(ServiceRequest(
                request_id=req["request_id"],
                investor_id=req["investor_id"],
                plot_no=req["plot_no"],
                request_type=req["request_type"],
                status=req["status"],
                description=req["description"],
                supporting_documents=req["supporting_documents"],
                assigned_officer_id=officer_id,
                work_order_status=req["work_order_status"],
                target_completion_date=req["target_completion_date"],
                completed_at=req.get("completed_at"),
                ticket_number=req["ticket_number"],
                priority=req["priority"],
                assigned_department=req["assigned_department"],
                work_order_number=req["work_order_number"],
                lease_id=req["lease_id"]
            ))

        # 13. Seed Call Logs
        print("Seeding Call Logs...")
        call_log_objects = {}
        for call in MOCK_CALL_LOGS:
            cl = CallLog(**call)
            db.add(cl)
            call_log_objects[call["id"]] = cl
        
        db.flush()

        # 14. Seed Campaigns
        print("Seeding Campaigns...")
        campaign_objects = {}
        for camp in MOCK_CAMPAIGNS:
            c = Campaign(**camp)
            db.add(c)
            campaign_objects[camp["id"]] = c
            
        db.flush()

        # 15. Seed Campaign Targets (linking campaign & call logs)
        print("Seeding Campaign Targets...")
        for target in MOCK_CAMPAIGNS_TARGETS:
            db.add(CampaignTarget(
                campaign_id=target["campaign_id"],
                phone_number=target["phone_number"],
                account_no=target["account_no"],
                csv_row_data=target["csv_row_data"],
                attempts_count=target["attempts_count"],
                call_status=target["call_status"],
                last_call_id=target["last_call_id"]
            ))

        # 16. Seed Notification Logs
        print("Seeding Notification Logs...")
        for notif in MOCK_NOTIFICATION_LOGS:
            db.add(NotificationLog(**notif))
            
        db.commit()
        print("\nDatabase upgraded and seeded successfully!")
        
        # Verify counts
        print("\nSummary of records in Upgraded Database:")
        print(f"- Users: {db.query(User).count()}")
        print(f"- Industrial Areas: {db.query(IndustrialArea).count()}")
        print(f"- Investors: {db.query(Investor).count()}")
        print(f"- Plots: {db.query(Plot).count()}")
        print(f"- Applications: {db.query(Application).count()}")
        print(f"- Leases: {db.query(Lease).count()}")
        print(f"- Lease Payments: {db.query(LeasePayment).count()}")
        print(f"- Payments: {db.query(Payment).count()}")
        print(f"- Complaints: {db.query(Complaint).count()}")
        print(f"- Grievance Feedbacks: {db.query(GrievanceFeedback).count()}")
        print(f"- Service Requests: {db.query(ServiceRequest).count()}")
        print(f"- FAQs: {db.query(FAQ).count()}")
        print(f"- Call Logs: {db.query(CallLog).count()}")
        print(f"- Campaigns: {db.query(Campaign).count()}")
        print(f"- Campaign Targets: {db.query(CampaignTarget).count()}")
        print(f"- Notification Logs: {db.query(NotificationLog).count()}")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
