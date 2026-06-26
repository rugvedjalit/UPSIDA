# UPSIDA Non-AI Backend System - Project Plan
## Tech Stack: FastAPI + PostgreSQL + React
## Architecture: Modular Monolith

---

## 1. Project Scope (Phase 1 - Non-AI Core Systems)

### **In Scope**
- ✅ Investor & Plot Management System
- ✅ Grievance Management System
- ✅ Property & Lease Management System
- ✅ Service Request Management System
- ✅ Application Tracking System
- ✅ Reporting Dashboard & Analytics

### **Out of Scope (Phase 1)**
- ❌ AI Voice Bot (Virtual Vaani)
- ❌ Payment Gateway Integration
- ❌ Communication Systems (SMS, Email, WhatsApp)
- ❌ Chatbot NLU/NLP

---

## 2. Modular Monolith Architecture

### **Core Principle**
Single deployable unit (monolith) internally divided into **strongly bounded modules**. Each module owns its models, schemas, services, and routes. Modules communicate only via **internal service interfaces** — never by importing another module's models directly.

```
┌──────────────────────────────────────────────────────────────────┐
│                  FRONTEND (React + Vite)                         │
│   ┌────────────┐   ┌───────────────┐   ┌──────────────────────┐ │
│   │  Investor  │   │  Admin Portal │   │   Citizen Portal     │ │
│   │  Portal    │   │  (Staff/Ops)  │   │   (Public)           │ │
│   └─────┬──────┘   └───────┬───────┘   └──────────┬───────────┘ │
└─────────┼──────────────────┼──────────────────────┼─────────────┘
          └──────────────────┼──────────────────────┘
                             │ HTTPS / REST API (v1)
┌────────────────────────────▼─────────────────────────────────────┐
│                    FastAPI Application                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  API Gateway Layer                       │   │
│  │   Auth Middleware │ CORS │ Rate Limiting │ Logging       │   │
│  └──────────────────────────┬───────────────────────────────┘   │
│                             │                                    │
│  ┌──────────────────────────▼───────────────────────────────┐   │
│  │               Module Router Registry                     │   │
│  │  /auth  /investors  /plots  /applications  /grievances   │   │
│  │  /service-requests  /leases  /dashboard  /reports        │   │
│  └──┬──────────┬──────────┬──────────┬──────────┬───────────┘   │
│     │          │          │          │          │               │
│  ┌──▼──┐  ┌───▼──┐  ┌────▼──┐  ┌───▼──┐  ┌───▼──────────┐    │
│  │AUTH │  │INVES │  │ PLOT  │  │ APP  │  │  GRIEVANCE   │    │
│  │MOD  │  │TOR   │  │ MOD   │  │ MOD  │  │  MODULE      │    │
│  └──┬──┘  │MOD   │  └────┬──┘  └───┬──┘  └───┬──────────┘    │
│     │     └───┬──┘       │         │          │               │
│  ┌──▼──┐  ┌───▼──┐  ┌────▼──┐  ┌───▼──┐  ┌───▼──────────┐    │
│  │SVC  │  │SVC   │  │ SVC   │  │ SVC  │  │   SVC        │    │
│  └──┬──┘  └───┬──┘  └────┬──┘  └───┬──┘  └───┬──────────┘    │
│     │         │           │         │          │               │
│  ┌──▼─────────▼───────────▼─────────▼──────────▼────────────┐  │
│  │              Shared Kernel (cross-cutting)                │  │
│  │   Base Models │ Enums │ Exceptions │ Pagination │ Utils   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                 SERVICE REQUESTS MODULE                  │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   LEASE MODULE                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              DASHBOARD / REPORTS MODULE                  │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────┬───────────────────────────────────┘
                               │ SQLAlchemy ORM
┌──────────────────────────────▼───────────────────────────────────┐
│                      PostgreSQL 15                               │
│  Schemas per module (logical separation, single DB)             │
│  public.investors │ public.plots │ public.applications           │
│  public.grievances │ public.service_requests │ public.leases     │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. Module Boundaries & Inter-Module Communication

### **Rule**: Modules never import each other's models. Cross-module data flows via **service interfaces only**.

```
┌─────────────────┐         ┌─────────────────┐
│  Application    │──uses──▶│  Investor       │
│  Module         │         │  Module         │
│                 │         │  .get_by_id()   │ ← interface call
└────────┬────────┘         └─────────────────┘
         │
         │ uses
         ▼
┌─────────────────┐         ┌─────────────────┐
│  Plot           │         │  Grievance      │
│  Module         │         │  Module         │
│  .get_by_id()   │         │  .register()    │
└─────────────────┘         └─────────────────┘
         │                           │
         └───────────────────────────┘
                    both use
                       │
              ┌────────▼────────┐
              │  Shared Kernel  │
              │  (no business   │
              │   logic)        │
              └─────────────────┘
```

### **Module Dependency Map**

| Module | Depends On (Interface Only) |
|--------|----------------------------|
| `auth` | — |
| `investors` | `auth` |
| `plots` | `investors` (read-only interface) |
| `applications` | `investors`, `plots` |
| `grievances` | `investors` |
| `service_requests` | `investors`, `leases` |
| `leases` | `investors`, `plots` |
| `dashboard` | all modules (read-only query interfaces) |

---

## 4. Project Structure (Modular Monolith)

```
upsida-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app, registers all module routers
│   │   ├── core/
│   │   │   ├── config.py             # Settings (pydantic-settings)
│   │   │   ├── database.py           # SQLAlchemy engine, session
│   │   │   ├── security.py           # JWT, password hashing
│   │   │   └── deps.py               # FastAPI dependency injection (get_db, get_current_user)
│   │   │
│   │   ├── shared/                   # Shared Kernel — no business logic
│   │   │   ├── base_model.py         # SQLAlchemy declarative base
│   │   │   ├── enums.py              # All system-wide enums (Status, Priority, Role)
│   │   │   ├── exceptions.py         # Custom HTTP exceptions
│   │   │   ├── pagination.py         # Generic paginated response schema
│   │   │   └── utils.py              # Ticket/ref number generators, date helpers
│   │   │
│   │   └── modules/
│   │       │
│   │       ├── auth/
│   │       │   ├── router.py         # POST /auth/login, /auth/refresh
│   │       │   ├── models.py         # User, Role
│   │       │   ├── schemas.py        # LoginRequest, TokenResponse, UserSchema
│   │       │   └── service.py        # authenticate(), create_user(), get_current_user()
│   │       │
│   │       ├── investors/
│   │       │   ├── router.py         # CRUD /investors
│   │       │   ├── models.py         # Investor
│   │       │   ├── schemas.py        # InvestorCreate, InvestorResponse
│   │       │   ├── service.py        # create(), get_by_id(), update()
│   │       │   └── interface.py      # ← Public API for other modules to call
│   │       │
│   │       ├── plots/
│   │       │   ├── router.py         # CRUD /plots, /industrial-areas
│   │       │   ├── models.py         # Plot, IndustrialArea
│   │       │   ├── schemas.py
│   │       │   ├── service.py
│   │       │   └── interface.py      # ← get_plot_by_id(), check_availability()
│   │       │
│   │       ├── applications/
│   │       │   ├── router.py         # /applications CRUD + status workflow
│   │       │   ├── models.py         # Application
│   │       │   ├── schemas.py
│   │       │   ├── service.py        # submit(), approve(), reject(), get_status()
│   │       │   └── interface.py      # ← get_application_status()
│   │       │
│   │       ├── grievances/
│   │       │   ├── router.py         # /grievances CRUD + assign + close
│   │       │   ├── models.py         # Grievance, GrievanceFeedback
│   │       │   ├── schemas.py
│   │       │   ├── service.py        # register(), assign(), close(), add_feedback()
│   │       │   └── interface.py
│   │       │
│   │       ├── leases/
│   │       │   ├── router.py         # /leases CRUD + dues
│   │       │   ├── models.py         # Lease, LeasePayment
│   │       │   ├── schemas.py
│   │       │   ├── service.py        # create(), get_dues(), renew()
│   │       │   └── interface.py      # ← get_lease_by_id(), get_dues()
│   │       │
│   │       ├── service_requests/
│   │       │   ├── router.py         # /service-requests CRUD + workflow
│   │       │   ├── models.py         # ServiceRequest
│   │       │   ├── schemas.py
│   │       │   ├── service.py        # create(), assign(), complete()
│   │       │   └── interface.py
│   │       │
│   │       └── dashboard/
│   │           ├── router.py         # /dashboard/stats, /reports/*
│   │           └── service.py        # aggregates via module interfaces only
│   │
│   ├── alembic/
│   │   └── versions/
│   ├── tests/
│   │   ├── test_investors.py
│   │   ├── test_applications.py
│   │   ├── test_grievances.py
│   │   └── ...
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── modules/                  # Mirrors backend module structure
│   │   │   ├── auth/
│   │   │   │   ├── pages/            # LoginPage.jsx
│   │   │   │   ├── hooks/            # useAuth.js
│   │   │   │   └── api.js
│   │   │   ├── investors/
│   │   │   │   ├── pages/            # InvestorList, InvestorDetail, Register
│   │   │   │   ├── components/       # InvestorCard, InvestorForm
│   │   │   │   ├── hooks/            # useInvestors.js
│   │   │   │   └── api.js
│   │   │   ├── plots/
│   │   │   │   ├── pages/
│   │   │   │   ├── components/
│   │   │   │   └── api.js
│   │   │   ├── applications/
│   │   │   │   ├── pages/
│   │   │   │   ├── components/
│   │   │   │   └── api.js
│   │   │   ├── grievances/
│   │   │   │   ├── pages/
│   │   │   │   ├── components/
│   │   │   │   └── api.js
│   │   │   ├── leases/
│   │   │   │   ├── pages/
│   │   │   │   ├── components/
│   │   │   │   └── api.js
│   │   │   ├── service-requests/
│   │   │   │   ├── pages/
│   │   │   │   ├── components/
│   │   │   │   └── api.js
│   │   │   └── dashboard/
│   │   │       ├── pages/
│   │   │       ├── components/       # Charts, StatCards
│   │   │       └── api.js
│   │   ├── shared/                   # Shared UI components
│   │   │   ├── components/           # Table, Modal, Form, Loader, Badge
│   │   │   ├── hooks/                # usePagination, useDebounce
│   │   │   ├── utils/                # formatDate, formatCurrency
│   │   │   └── constants.js          # Enums mirrored from backend
│   │   ├── router/
│   │   │   └── index.jsx             # All routes defined here
│   │   ├── store/
│   │   │   └── authStore.js          # Zustand auth state
│   │   ├── lib/
│   │   │   └── axios.js              # Axios instance + interceptors
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## 5. Database Schema (PostgreSQL)

All tables in `public` schema. Logical module ownership via naming convention.

Legend: ✅ Pre-built (exists in DB) | 🆕 New / suggested addition | ⚠️ Pre-built but needs alteration

---

### **users** ✅ Pre-built
```sql
-- EXISTS
id (serial PK), username, email, password_hash, role,
phone_number, is_active, created_at

-- 🆕 ADD
department varchar,
full_name varchar,
last_login timestamp,
updated_at timestamp
```

---

### **investors** ✅ Pre-built
```sql
-- EXISTS
investor_id (varchar PK), company_name, owner_name, phone, email,
city, industry_type, user_id (FK users), pan_number, gst_number,
created_at

-- 🆕 ADD
investor_code varchar UNIQUE,   -- human-readable reference code
address text,
state varchar,
pincode varchar,
status varchar DEFAULT 'active',
updated_at timestamp
```

---

### **plots** ✅ Pre-built
```sql
-- EXISTS
plot_id (varchar PK), plot_no, city, industrial_area,
size_sq_m, status, price, sector, created_at

-- 🆕 ADD
plot_type varchar,              -- industrial / commercial / warehouse
base_rate numeric,              -- replaces price for clarity
area_id (FK industrial_areas),  -- link to new industrial_areas table
updated_at timestamp
```

---

### **industrial_areas** 🆕 New Table
```sql
-- NOT IN DB — suggested new
id (uuid PK), area_name, location, district,
total_plots int, infrastructure_details (jsonb),
connectivity_info (jsonb), created_at, updated_at
```

---

### **applications** ✅ Pre-built
```sql
-- EXISTS
application_id (varchar PK), investor_id (FK), plot_no,
application_date, status, pending_action, document_urls (json),
reviewer_notes, assigned_officer_id (FK users),
created_at, updated_at

-- 🆕 ADD
application_number varchar UNIQUE,   -- auto-generated ref (e.g. APP-2024-001)
application_type varchar,            -- new_allotment / transfer / renewal
priority varchar DEFAULT 'normal',
deficiency_remarks text,             -- replaces reviewer_notes or used alongside
approved_by (FK users),
approved_date timestamp
```

---

### **complaints** ✅ Pre-built  *(mapped to grievances in project plan)*
```sql
-- EXISTS
ticket_id (varchar PK), investor_id (FK), plot_no, issue,
status, category, priority, assigned_officer_id (FK users),
resolution_details, resolved_at, user_feedback_rating,
feedback_comment, created_at, updated_at

-- 🆕 ADD
ticket_number varchar UNIQUE,        -- rename / alias of ticket_id
sub_category varchar,
assigned_department varchar,
expected_closure_date date,
```

> **Note**: `complaints` table covers the `grievances` module. Rename to `grievances` in new migrations or alias via view.

---

### **grievance_feedback** 🆕 New Table  *(currently inline in complaints)*
```sql
-- NOT IN DB — suggested to split out from complaints table
id (uuid PK), complaint_id (FK complaints),
satisfaction_rating int (1-5), feedback_text text, submitted_at timestamp
```

---

### **leases** ✅ Pre-built
```sql
-- EXISTS
lease_id (varchar PK), investor_id (FK), plot_no (FK plots),
lease_start (date), lease_end (date), status,
monthly_billing_rate, security_deposit, agreement_file_url, created_at

-- 🆕 ADD
lease_number varchar UNIQUE,         -- human-readable ref
lease_tenure_years int,
lease_type varchar,                  -- standard / long-term / provisional
maintenance_charge numeric,
updated_at timestamp
```

---

### **lease_payments** 🆕 New Table  *(currently in payments table — mixed)*
```sql
-- NOT IN DB as separate table — currently merged in payments
id (uuid PK), lease_id (FK leases), billing_period varchar,
due_date date, amount numeric, payment_type varchar,
status varchar, outstanding_amount numeric,
created_at, updated_at
```

---

### **payments** ✅ Pre-built  *(Phase 2 — payment gateway, keep as-is)*
```sql
-- EXISTS (out of Phase 1 scope, no changes needed now)
payment_id, investor_id, plot_no, amount_due, due_date,
status, payment_type, payment_link, transaction_id,
payment_method, paid_at, gateway_response (json), created_at
```

---

### **service_requests** ✅ Pre-built
```sql
-- EXISTS
request_id (varchar PK), investor_id (FK), plot_no,
request_type, status, description, supporting_documents (json),
assigned_officer_id (FK users), work_order_status,
target_completion_date, completed_at, created_at, updated_at

-- 🆕 ADD
ticket_number varchar UNIQUE,        -- auto-generated ref (SR-2024-001)
priority varchar DEFAULT 'normal',
assigned_department varchar,
work_order_number varchar,
lease_id (FK leases nullable)        -- link to lease if applicable
```

---

### **faqs** ✅ Pre-built  *(AI/chatbot use — Phase 2, no changes needed)*
```sql
-- EXISTS (keep as-is, used by AI layer later)
faq_id, question, answer, category, is_active
```

---

### **call_logs** ✅ Pre-built  *(AI/communication — Phase 2, out of scope)*
```sql
-- EXISTS (out of Phase 1 scope)
id, phone_number, direction, duration_seconds, call_status,
initiated_at, completed_at, digits_pressed, transcript_log
```

---

### **campaigns / campaign_targets** ✅ Pre-built  *(AI outbound — Phase 2, out of scope)*
```sql
-- EXISTS (out of Phase 1 scope)
campaigns: id, name, campaign_type, status, scheduled_start, max_retries, created_at
campaign_targets: id, campaign_id, phone_number, account_no, csv_row_data,
                  attempts_count, call_status, last_call_id
```

---

### **notification_logs** ✅ Pre-built  *(Communication — Phase 2, out of scope)*
```sql
-- EXISTS (out of Phase 1 scope)
id, recipient, channel, message_content, delivery_status, sent_at
```

---

### Schema Change Summary

| Table | Status | Action for Phase 1 |
|-------|--------|--------------------|
| `users` | ✅ Pre-built | Add: `department`, `full_name`, `last_login`, `updated_at` |
| `investors` | ✅ Pre-built | Add: `investor_code`, `address`, `state`, `pincode`, `status`, `updated_at` |
| `plots` | ✅ Pre-built | Add: `plot_type`, `area_id` (FK), `updated_at`; rename `price` → `base_rate` |
| `industrial_areas` | 🆕 New | Create full table |
| `applications` | ✅ Pre-built | Add: `application_number`, `application_type`, `priority`, `approved_by`, `approved_date` |
| `complaints` | ✅ Pre-built | Add: `sub_category`, `assigned_department`, `expected_closure_date`; alias as `grievances` |
| `grievance_feedback` | 🆕 New | Split feedback out of complaints into own table |
| `leases` | ✅ Pre-built | Add: `lease_number`, `lease_tenure_years`, `lease_type`, `maintenance_charge`, `updated_at` |
| `lease_payments` | 🆕 New | Create table (separate from `payments`) |
| `service_requests` | ✅ Pre-built | Add: `ticket_number`, `priority`, `assigned_department`, `work_order_number`, `lease_id` |
| `payments` | ✅ Pre-built | No change (Phase 2 scope) |
| `faqs` | ✅ Pre-built | No change (Phase 2 / AI scope) |
| `call_logs` | ✅ Pre-built | No change (Phase 2 / AI scope) |
| `campaigns` | ✅ Pre-built | No change (Phase 2 / AI scope) |
| `campaign_targets` | ✅ Pre-built | No change (Phase 2 / AI scope) |
| `notification_logs` | ✅ Pre-built | No change (Phase 2 / Communication scope) |

---

## 6. API Endpoints

All routes prefixed with `/api/v1/`

### Auth
```
POST  /auth/login
POST  /auth/refresh
GET   /users/me
POST  /users                    [admin]
GET   /users                    [admin]
```

### Investors & Plots
```
POST  /investors
GET   /investors
GET   /investors/{id}
PUT   /investors/{id}

GET   /industrial-areas
GET   /industrial-areas/{id}
GET   /plots
GET   /plots/{id}
GET   /plots/available          ?area_id=&size_min=&size_max=
POST  /plots                    [admin]
PUT   /plots/{id}               [admin]
```

### Applications
```
POST  /applications
GET   /applications
GET   /applications/{id}
GET   /applications/{id}/status
PATCH /applications/{id}/approve    [admin]
PATCH /applications/{id}/reject     [admin]
PATCH /applications/{id}/deficiency [admin]
```

### Grievances
```
POST  /grievances
GET   /grievances
GET   /grievances/{id}
PATCH /grievances/{id}/assign       [admin]
PATCH /grievances/{id}/close        [admin]
POST  /grievances/{id}/feedback
```

### Leases
```
POST  /leases                   [admin]
GET   /leases
GET   /leases/{id}
GET   /leases/{id}/dues
GET   /leases/{id}/payments
PATCH /leases/{id}/renew        [admin]
```

### Service Requests
```
POST  /service-requests
GET   /service-requests
GET   /service-requests/{id}
PATCH /service-requests/{id}/assign     [admin]
PATCH /service-requests/{id}/complete   [admin]
```

### Dashboard & Reports
```
GET   /dashboard/summary
GET   /dashboard/grievances-stats
GET   /dashboard/applications-stats
GET   /dashboard/service-requests-stats
GET   /reports/plots
GET   /reports/grievances        ?from=&to=&dept=
GET   /reports/leases-dues
```

---

## 7. Technology Stack

### Backend
| Tool | Version | Purpose |
|------|---------|---------|
| FastAPI | 0.111+ | Web framework |
| SQLAlchemy | 2.0+ | ORM |
| Alembic | 1.13+ | DB migrations |
| Pydantic | v2 | Request/response validation |
| pydantic-settings | 2.x | Config from .env |
| python-jose | 3.x | JWT |
| passlib[bcrypt] | 1.7+ | Password hashing |
| psycopg2-binary | 2.9+ | PostgreSQL driver |
| uvicorn | 0.29+ | ASGI server |
| loguru | 0.7+ | Structured logging |

### Frontend
| Tool | Version | Purpose |
|------|---------|---------|
| React | 18+ | UI framework |
| Vite | 5+ | Build tool |
| React Router | v6 | Routing |
| TanStack Query | v5 | Server state, caching |
| Zustand | 4+ | Client state (auth) |
| React Hook Form | 7+ | Forms |
| Zod | 3+ | Schema validation |
| Axios | 1.x | HTTP client |
| Ant Design | 5+ | UI component library |
| Recharts | 2+ | Dashboard charts |

### Infrastructure
| Tool | Purpose |
|------|---------|
| PostgreSQL 15 | Primary database |
| Nginx | Reverse proxy (production) |

---

## 8. Modular Monolith Rules (Enforced)

| Rule | Description |
|------|-------------|
| **No cross-module model import** | Module A never imports `Module B's models.py` |
| **Interface-only communication** | Use `interface.py` to expose public functions |
| **Shared Kernel is logic-free** | Only types, enums, base classes, utilities |
| **Each module owns its migrations** | Alembic version files named by module |
| **One DB, logical separation** | Table prefixes reflect module ownership |
| **Future-safe** | Each module can be extracted to a microservice later |

---

## 9. Development Phases

### Phase 1.1 — Foundation (Week 1-2)
- [ ] `core/` setup: config, database, security, deps
- [ ] `shared/` setup: base model, enums, exceptions, pagination
- [ ] Auth module: User model, JWT login/refresh
- [ ] React + Vite setup: routing, Axios instance, auth store, layout

### Phase 1.2 — Investors & Plots (Week 3-4)
- [ ] Investor module: CRUD + interface
- [ ] Plot module: CRUD + availability filter + interface
- [ ] Industrial area module
- [ ] Frontend: Investor registration, plot listing/search

### Phase 1.3 — Applications (Week 5-6)
- [ ] Application module: submit, approve/reject, deficiency, status
- [ ] Document checklist (JSONB)
- [ ] Frontend: Application form, status tracker, admin approval panel

### Phase 1.4 — Grievances (Week 7-8)
- [ ] Grievance module: register, assign, close, feedback
- [ ] Auto ticket number generation
- [ ] Priority + department routing logic
- [ ] Frontend: Grievance form, tracker, admin panel

### Phase 1.5 — Leases & Service Requests (Week 9-10)
- [ ] Lease module: create, dues, payment history, renewal
- [ ] Service request module: create, assign, complete
- [ ] Frontend: Lease details, SR forms, admin views

### Phase 1.6 — Dashboard & Reports (Week 11-12)
- [ ] Dashboard aggregation APIs (via module interfaces)
- [ ] Frontend: Summary cards, charts, filterable reports
- [ ] Testing, bug fixes, documentation

---

## 10. Priority Matrix

| Priority | Module | Weeks |
|----------|--------|-------|
| P0 | Auth + Foundation | 1-2 |
| P1 | Investors + Plots | 3-4 |
| P1 | Applications | 5-6 |
| P2 | Grievances | 7-8 |
| P2 | Leases + Service Requests | 9-10 |
| P3 | Dashboard + Reports | 11-12 |

**Total**: 12 weeks

---

## 11. Future Phase 2 Integration Points

The modular monolith structure makes it straightforward to expose module interfaces as microservice APIs later:

```
Phase 1 (Now)                     Phase 2 (Future)
─────────────────────             ──────────────────────────────────
Modular Monolith          ──▶     Same modules + new integrations
(FastAPI + PostgreSQL)
                                  ┌─────────────────────────────┐
                                  │  AI Layer (Virtual Vaani)   │
                                  │  calls same REST API        │
                                  └─────────────────────────────┘

                                  ┌─────────────────────────────┐
                                  │  Communication Module       │
                                  │  SMS │ Email │ WhatsApp     │
                                  └─────────────────────────────┘

                                  ┌─────────────────────────────┐
                                  │  Payment Module             │
                                  │  UPI │ Net Banking          │
                                  └─────────────────────────────┘
```

---

## 12. Quick Start

```bash
# Setup
git clone <repo> && cd upsida-platform

# Backend
cd backend
cp .env.example .env
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd ../frontend
npm install
npm run dev
```

API docs available at: `http://localhost:8000/docs`

---

*Architecture: Modular Monolith | Single deployable, module-isolated, microservice-ready*

---

## 13. Module Objectives & Business Contribution

### How modules work together
Each module has a distinct business responsibility. They are independent but feed data into each other through interfaces, forming the complete UPSIDA investor lifecycle — from first inquiry to active lease management.

```
INVESTOR LIFECYCLE FLOW
────────────────────────────────────────────────────────────────────
  [Auth]  →  [Investors]  →  [Plots]  →  [Applications]
                                               │
                              ┌────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │      [Leases]      │
                    └─────────┬──────────┘
                              │
               ┌──────────────┼──────────────┐
               ▼              ▼              ▼
         [Grievances]  [Service Req.]  [Dashboard]
────────────────────────────────────────────────────────────────────
```

---

### Auth Module
**Business Role**: Gatekeeper for all system operations.

Controls who can access what. UPSIDA staff, officers, and department heads each get role-based access. Without auth, no module is accessible. Every action (approve, assign, close) is tied to a logged-in user, creating an audit trail across the entire platform.

**Contributes to**: Every module — all modules consume `get_current_user()` from auth to enforce permissions.

---

### Investors Module
**Business Role**: Master registry of all investors and industrial units.

Every entity that interacts with UPSIDA — a company applying for a plot, a unit holder raising a grievance, an allottee with a lease — is first registered as an investor. This module is the single source of truth for investor identity.

**Contributes to**:
- `Applications` — who is applying
- `Grievances` — who is complaining
- `Leases` — who holds the lease
- `Service Requests` — who is requesting service
- `Dashboard` — investor count, status breakdown

---

### Plots Module
**Business Role**: Inventory management of UPSIDA's industrial land assets.

Tracks every plot across all industrial areas — its size, location, sector, pricing, and current availability status. When a plot is allotted, this module marks it as occupied. When a lease expires, it becomes available again.

**Contributes to**:
- `Applications` — which plot is being applied for
- `Leases` — which plot is under lease
- `Dashboard` — occupancy rate, available inventory reports

---

### Applications Module
**Business Role**: Manages the allotment request lifecycle from submission to decision.

When an investor wants a plot, they submit an application. This module tracks it through stages: submitted → under review → document deficiency → approved / rejected. It enforces document checklist completion and records the approving officer.

**Contributes to**:
- `Leases` — an approved application triggers lease creation
- `Dashboard` — pending approvals, approval turnaround time
- `Grievances` — investors may raise grievances about application delays

---

### Grievances Module
**Business Role**: Ensures investor complaints are heard, tracked, and resolved transparently.

Investors can report infrastructure issues, service failures, billing disputes, or administrative problems. Each complaint gets a unique ticket, is routed to the right department, and tracked until closure. Feedback after closure measures service quality.

**Contributes to**:
- `Dashboard` — open complaints, resolution SLA, department-wise performance
- `Service Requests` — a grievance about infrastructure may spawn a service request

---

### Leases Module
**Business Role**: Core financial and legal backbone of the UPSIDA–investor relationship.

Once a plot is allotted, a lease agreement is created. This module manages the lease lifecycle: active, renewal due, expired. It tracks monthly billing, maintenance charges, outstanding dues, and payment history — without processing actual payments (Phase 2).

**Contributes to**:
- `Service Requests` — lease holders raise requests against their leased plot
- `Dashboard` — dues outstanding, expiring leases, revenue insights
- `Grievances` — billing disputes trace back to lease records

---

### Service Requests Module
**Business Role**: Manages operational maintenance and infrastructure service delivery.

Lease holders raise service requests for physical issues — road repair, water supply, power, drainage, or documentation needs. Each request is assigned to a department, tracked via work order, and closed upon completion with investor confirmation.

**Contributes to**:
- `Dashboard` — open work orders, department workload, SLA compliance
- `Grievances` — unresolved or repeatedly raised SRs can escalate to grievances

---

### Dashboard & Reports Module
**Business Role**: Gives UPSIDA management a real-time operational view of the entire platform.

Aggregates data from all modules to present KPIs: plot occupancy, pending applications, open grievances, active service requests, lease dues, department performance. Filterable reports help management make decisions and track accountability.

**Contributes to**: Nothing (read-only consumer). It reads from all module interfaces but writes to none.

---

### Cross-Module Business Flow Example

> **Scenario**: A new investor signs up, gets a plot, and later raises a complaint.

```
1. Staff registers investor        →  Investors module
2. Investor applies for plot       →  Applications module
                                      (reads investor from Investors,
                                       checks plot from Plots)
3. Officer approves application    →  Applications module marks approved
4. Lease is created                →  Leases module
                                      (reads investor + plot)
5. Investor raises billing dispute →  Grievances module
                                      (reads investor from Investors)
6. Officer resolves + closes       →  Grievances module
7. All activity visible on board   →  Dashboard module
                                      (reads from all above)
```
