# Database Schema Upgrade Report: Conversational Voice Bot Platform for UPSIDA

**Document Reference:** [UPSIDA_DB_SCHEMA_UPGRADE_REPORT.md](file:///home/soc/rugved/UPSIDA/UPSIDA_DB_SCHEMA_UPGRADE_REPORT.md)  
**Role:** Senior Software Architect, Lead Database Architect, and Systems Analyst  

---

## 1. Executive Summary

This report provides a details analysis and schema migration blueprint for upgrading the baseline SQLAlchemy database schema to support the **UPSIDA Conversational Platform (Virtual Vaani)**. 

The baseline schema provides basic record types but lacks fields and entities needed for:
*   **Authentication & Access Control:** No credential store for portal logins or staff roles.
*   **Telephony Audits & Campaign Operations:** No logs for SIP calls, campaign targets, or queues.
*   **Transactional Payments:** Lacks payment links, method tags, and confirmation callbacks.
*   **Workflow Tracking:** Lacks assignment of complaints/service requests to internal officers.
*   **Future AI Support:** Needs placeholders for call speech transcripts and custom logging data.

---

## 2. Table-by-Table Upgrades

The tables below describe the exact upgrades required for each of the 8 baseline tables, including field names, types, and constraints.

### 1. `investors`
*   **Baseline State:** Minimal contact details. No relationship to a system login credential.
*   **Upgrades Required:**
    *   Add `user_id` to link company records to a portal login.
    *   Add tax registration columns (`pan_number`, `gst_number`) for identity verification.
    *   Add `created_at` timestamp.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    pan_number = Column(String(10), nullable=True)
    gst_number = Column(String(15), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```

### 2. `plots`
*   **Baseline State:** Core dimensional specs. Lacks zonal context.
*   **Upgrades Required:**
    *   Add `sector` to specify the plot location area.
    *   Add `created_at` timestamp.
    *   Define plot status as a standard status enum.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    sector = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```

### 3. `applications`
*   **Baseline State:** Minimal application records. Lacks documents or assignment.
*   **Upgrades Required:**
    *   Add `document_urls` (JSON) to store links to uploaded documents (IDs, project profiles).
    *   Add `assigned_officer_id` to route allotments to reviewers.
    *   Add `reviewer_notes` and standard timestamps.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    document_urls = Column(JSON, nullable=True)
    reviewer_notes = Column(Text, nullable=True)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    ```

### 4. `leases`
*   **Baseline State:** Dates and status fields. Lacks financial rates.
*   **Upgrades Required:**
    *   Add `monthly_billing_rate` to calculate dues automatically.
    *   Add `security_deposit` and `agreement_file_url` links.
    *   Add standard timestamps.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    monthly_billing_rate = Column(Float, nullable=False, default=0.0)
    security_deposit = Column(Float, nullable=False, default=0.0)
    agreement_file_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```

### 5. `payments`
*   **Baseline State:** Due dates, status, and amount. Lacks transaction tracking.
*   **Upgrades Required:**
    *   Add `payment_type` to separate lease rents from maintenance fees.
    *   Add `payment_link` to store the generated short-lived payment link.
    *   Add transaction metadata (`transaction_id`, `payment_method`, `paid_at`, `gateway_response`).
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    payment_type = Column(String(32), nullable=False, default="lease_rent") # 'lease_rent', 'maintenance', 'utility'
    payment_link = Column(String, nullable=True)
    transaction_id = Column(String(64), unique=True, index=True, nullable=True)
    payment_method = Column(String(32), nullable=True) # 'upi', 'card', 'netbanking'
    paid_at = Column(DateTime, nullable=True)
    gateway_response = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```

### 6. `complaints`
*   **Baseline State:** Simple complaint text. No routing or rating capabilities.
*   **Upgrades Required:**
    *   Add `category` (roads, power, drainage) and `priority` (low, medium, high) for ticket routing.
    *   Add `assigned_officer_id` to route tickets to regional offices.
    *   Add `resolution_details` and `user_feedback_rating` to log customer feedback.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    category = Column(String(64), nullable=False, default="general")
    priority = Column(String(16), nullable=False, default="medium")
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolution_details = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    user_feedback_rating = Column(Integer, nullable=True)
    feedback_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    ```

### 7. `service_requests`
*   **Baseline State:** Type and status. Lacks documents and target dates.
*   **Upgrades Required:**
    *   Add `description` and `supporting_documents` (JSON).
    *   Add `assigned_officer_id` and `work_order_status` tracking.
    *   Add target completion dates.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    description = Column(Text, nullable=True)
    supporting_documents = Column(JSON, nullable=True)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    work_order_status = Column(String(64), nullable=True) # 'pending', 'active', 'completed'
    target_completion_date = Column(Date, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    ```

### 8. `faqs`
*   **Baseline State:** Flat question and answer fields.
*   **Upgrades Required:**
    *   Add `category` to filter FAQ groups.
    *   Add `is_active` boolean to manage document publishing.
*   **Upgraded Schema Fields:**
    ```python
    # New Fields to Add
    category = Column(String(64), nullable=False, default="general", index=True)
    is_active = Column(Boolean, default=True)
    ```

---

## 3. New Tables to Introduce

To support user portal logins, telephony channels, and outbound campaigns, the database requires **5 new tables**.

```
┌────────────────────────────────────────────────────────┐
│                   NEW DATABASE TABLES                  │
├───────────────────┬────────────────────────────────────┤
│ Table Name        │ Purpose                            │
├───────────────────┼────────────────────────────────────┤
│ users             │ Auth credentials and system roles  │
│ call_logs         │ Call audits, durations & metrics   │
│ campaigns         │ Outbound campaign scheduler        │
│ campaign_targets  │ Targets mapping and call attempts  │
│ notification_logs │ Logs SMS, email, & WhatsApp alerts │
└───────────────────┴────────────────────────────────────┘
```

1.  **`users`:** Stores system user records.
    ```python
    class User(Base):
        __tablename__ = "users"
        id = Column(Integer, primary_key=True, autoincrement=True)
        username = Column(String(64), unique=True, index=True, nullable=False)
        email = Column(String(120), unique=True, index=True, nullable=False)
        password_hash = Column(String(128), nullable=False)
        role = Column(String(32), nullable=False, default="investor") # 'admin', 'officer', 'investor'
        phone_number = Column(String(16), unique=True, index=True, nullable=False)
        is_active = Column(Boolean, default=True)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```
2.  **`call_logs`:** Audits inbound and outbound calls.
    ```python
    class CallLog(Base):
        __tablename__ = "call_logs"
        id = Column(String(64), primary_key=True, index=True) # SIP Call ID
        phone_number = Column(String(16), nullable=False, index=True)
        direction = Column(String(8), nullable=False) # 'inbound', 'outbound'
        duration_seconds = Column(Integer, default=0)
        call_status = Column(String(32), nullable=False, index=True) # 'connected', 'busy', 'no-answer'
        initiated_at = Column(DateTime, default=datetime.datetime.utcnow)
        completed_at = Column(DateTime, nullable=True)
        digits_pressed = Column(String(32), nullable=True) # Log DTMF inputs
        transcript_log = Column(Text, nullable=True) # Future speech transcripts placeholder
    ```
3.  **`campaigns`:** Manages outbound campaigns.
    ```python
    class Campaign(Base):
        __tablename__ = "campaigns"
        id = Column(String(64), primary_key=True, index=True)
        name = Column(String(128), nullable=False)
        campaign_type = Column(String(64), nullable=False) # 'due_reminder', 'survey'
        status = Column(String(32), nullable=False, default="pending", index=True) # 'pending', 'active'
        scheduled_start = Column(DateTime, nullable=False)
        max_retries = Column(Integer, default=3)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```
4.  **`campaign_targets`:** Tracks call list targets.
    ```python
    class CampaignTarget(Base):
        __tablename__ = "campaign_targets"
        id = Column(Integer, primary_key=True, autoincrement=True)
        campaign_id = Column(String(64), ForeignKey("campaigns.id"), nullable=False)
        phone_number = Column(String(16), nullable=False, index=True)
        account_no = Column(String(64), nullable=True)
        csv_row_data = Column(JSON, nullable=True)
        attempts_count = Column(Integer, default=0)
        call_status = Column(String(32), default="queued", index=True) # 'queued', 'ringing', 'completed'
        last_call_id = Column(String(64), ForeignKey("call_logs.id"), nullable=True)
    ```
5.  **`notification_logs`:** Logs outgoing system alerts.
    ```python
    class NotificationLog(Base):
        __tablename__ = "notification_logs"
        id = Column(Integer, primary_key=True, autoincrement=True)
        recipient = Column(String(120), nullable=False, index=True)
        channel = Column(String(16), nullable=False) # 'sms', 'email', 'whatsapp'
        message_content = Column(Text, nullable=False)
        delivery_status = Column(String(32), nullable=False, default="sent")
        sent_at = Column(DateTime, default=datetime.datetime.utcnow)
    ```

---

## 4. DDL Migration Commands (SQL)

The SQL DDL queries below can be used to apply these upgrades to a PostgreSQL database:

```sql
-- 1. Create User Authentication Table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'investor',
    phone_number VARCHAR(16) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_phone ON users(phone_number);

-- 2. Alter Investors Table
ALTER TABLE investors ADD COLUMN user_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE investors ADD COLUMN pan_number VARCHAR(10);
ALTER TABLE investors ADD COLUMN gst_number VARCHAR(15);
ALTER TABLE investors ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_investors_phone ON investors(phone);

-- 3. Alter Plots Table
ALTER TABLE plots ADD COLUMN sector VARCHAR(64);
ALTER TABLE plots ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_plots_status ON plots(status);

-- 4. Alter Applications Table
ALTER TABLE applications ADD COLUMN document_urls JSONB;
ALTER TABLE applications ADD COLUMN reviewer_notes TEXT;
ALTER TABLE applications ADD COLUMN assigned_officer_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE applications ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE applications ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_applications_status ON applications(status);

-- 5. Alter Leases Table
ALTER TABLE leases ADD COLUMN monthly_billing_rate DOUBLE PRECISION DEFAULT 0.0;
ALTER TABLE leases ADD COLUMN security_deposit DOUBLE PRECISION DEFAULT 0.0;
ALTER TABLE leases ADD COLUMN agreement_file_url VARCHAR(256);
ALTER TABLE leases ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_leases_status ON leases(status);

-- 6. Alter Payments Table
ALTER TABLE payments ADD COLUMN payment_type VARCHAR(32) NOT NULL DEFAULT 'lease_rent';
ALTER TABLE payments ADD COLUMN payment_link VARCHAR(512);
ALTER TABLE payments ADD COLUMN transaction_id VARCHAR(64) UNIQUE;
ALTER TABLE payments ADD COLUMN payment_method VARCHAR(32);
ALTER TABLE payments ADD COLUMN paid_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE payments ADD COLUMN gateway_response JSONB;
ALTER TABLE payments ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_due_date ON payments(due_date);

-- 7. Alter Complaints Table
ALTER TABLE complaints ADD COLUMN category VARCHAR(64) NOT NULL DEFAULT 'general';
ALTER TABLE complaints ADD COLUMN priority VARCHAR(16) NOT NULL DEFAULT 'medium';
ALTER TABLE complaints ADD COLUMN assigned_officer_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE complaints ADD COLUMN resolution_details TEXT;
ALTER TABLE complaints ADD COLUMN resolved_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE complaints ADD COLUMN user_feedback_rating INTEGER;
ALTER TABLE complaints ADD COLUMN feedback_comment TEXT;
ALTER TABLE complaints ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE complaints ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_complaints_status ON complaints(status);

-- 8. Alter Service Requests Table
ALTER TABLE service_requests ADD COLUMN description TEXT;
ALTER TABLE service_requests ADD COLUMN supporting_documents JSONB;
ALTER TABLE service_requests ADD COLUMN assigned_officer_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
ALTER TABLE service_requests ADD COLUMN work_order_status VARCHAR(64);
ALTER TABLE service_requests ADD COLUMN target_completion_date DATE;
ALTER TABLE service_requests ADD COLUMN completed_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE service_requests ADD COLUMN created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE service_requests ADD COLUMN updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_service_requests_status ON service_requests(status);

-- 9. Alter FAQs Table
ALTER TABLE faqs ADD COLUMN category VARCHAR(64) NOT NULL DEFAULT 'general';
ALTER TABLE faqs ADD COLUMN is_active BOOLEAN DEFAULT TRUE;
CREATE INDEX idx_faqs_category ON faqs(category);

-- 10. Create CallLog Table
CREATE TABLE call_logs (
    id VARCHAR(64) PRIMARY KEY,
    phone_number VARCHAR(16) NOT NULL,
    direction VARCHAR(8) NOT NULL,
    duration_seconds INTEGER DEFAULT 0,
    call_status VARCHAR(32) NOT NULL,
    initiated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    digits_pressed VARCHAR(32),
    transcript_log TEXT
);
CREATE INDEX idx_call_logs_phone ON call_logs(phone_number);
CREATE INDEX idx_call_logs_status ON call_logs(call_status);

-- 11. Create Campaign Table
CREATE TABLE campaigns (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    campaign_type VARCHAR(64) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'pending',
    scheduled_start TIMESTAMP WITH TIME ZONE NOT NULL,
    max_retries INTEGER DEFAULT 3,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_campaigns_status ON campaigns(status);

-- 12. Create CampaignTarget Table
CREATE TABLE campaign_targets (
    id SERIAL PRIMARY KEY,
    campaign_id VARCHAR(64) NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    phone_number VARCHAR(16) NOT NULL,
    account_no VARCHAR(64),
    csv_row_data JSONB,
    attempts_count INTEGER DEFAULT 0,
    call_status VARCHAR(32) DEFAULT 'queued',
    last_call_id VARCHAR(64) REFERENCES call_logs(id) ON DELETE SET NULL
);
CREATE INDEX idx_campaign_targets_phone ON campaign_targets(phone_number);
CREATE INDEX idx_campaign_targets_status ON campaign_targets(call_status);

-- 13. Create NotificationLog Table
CREATE TABLE notification_logs (
    id SERIAL PRIMARY KEY,
    recipient VARCHAR(120) NOT NULL,
    channel VARCHAR(16) NOT NULL,
    message_content TEXT NOT NULL,
    delivery_status VARCHAR(32) NOT NULL DEFAULT 'sent',
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_notification_logs_recipient ON notification_logs(recipient);
```

---

## 5. Future AI Readiness Checks

*   **Speech Transcripts (`call_logs.transcript_log`):** Storing transcription texts directly in the call records allows offline sentiment evaluation and NLP model fine-tuning without having to parse audio binaries continuously.
*   **Keypad Input Audits (`call_logs.digits_pressed`):** Captures raw DTMF feedback, providing baseline data for testing voice bot recognition accuracy.
*   **Unstructured JSON Storage (`campaign_targets.csv_row_data` & `service_requests.supporting_documents`):** Enables storing dynamically parsed variables from RAG documents or custom parameters without requiring schema alters in the future.
*   **Feedback Loops (`complaints.user_feedback_rating`):** Accumulates the necessary training labels to implement automated feedback routing and supervisor alerts.
