# UPSIDA POC Project

This project contains a mock database, seed script, FastAPI backend, and an interactive frontend dashboard for the UPSIDA proof-of-concept (POC) database.

---

## Directory Structure

```text
/home/soc/UPSIDA
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── database.py   # Database connection configuration (SQLAlchemy)
│   │   ├── models.py     # Database tables schemas (8 Core Entities)
│   │   └── main.py       # FastAPI application & API endpoints (with CORS enabled)
│   ├── venv/             # Python virtual environment
│   ├── requirements.txt  # Python backend dependencies
│   └── seed.py           # Database seeding script (creates tables & inserts mock data)
├── frontend/
│   ├── index.html        # Main dashboard UI
│   ├── styles.css        # Premium dark-mode glassmorphic styles
│   └── app.js            # Frontend JavaScript client app
└── README.md             # Documentation (this file)
```

---

## Part 1: Backend Setup & Running

### 1. Database Details
* **Database Name**: `upsida`
* **PostgreSQL Port**: `5435`
* **Default Superuser**: `postgres`
* **Password**: `postgres`
* **Authentication**: Password Authentication (scram-sha-256) via TCP Loopback `127.0.0.1`

### 2. How to Seed the Database
To clear the database and populate the mock data:
```bash
# From the project root (/home/soc/UPSIDA)
sudo chmod o+x /home/soc
sudo -u postgres ./backend/venv/bin/python3 backend/seed.py
sudo chmod o-x /home/soc
```

### 3. How to Start the FastAPI Server
To launch the backend API:
```bash
# 1. Navigate to the backend directory
cd /home/soc/UPSIDA/backend

# 2. Activate the virtual environment
source venv/bin/activate

# 3. Run the FastAPI development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Once started, the API endpoints will be live at `http://localhost:8000`. You can test by navigating to the interactive Swagger documentation at `http://localhost:8000/docs`.

---

## Part 2: Frontend Setup & Running

The frontend is a pure client-side application. It communicates directly with the FastAPI backend using standard HTTP fetch requests.

### 1. How to serve the Frontend
You can serve the frontend files using any simple web server, such as:

* **Using Python's built-in HTTP server (Easiest)**:
  ```bash
  # From the project root (/home/soc/UPSIDA)
  cd frontend
  python3 -m http.server 3000
  ```
  Then open your browser and navigate to: `http://localhost:3000`

* **Using Node.js live-server / serve**:
  ```bash
  cd frontend
  npx live-server --port=3000
  ```

### 2. Frontend Features
* **Live Connection Status**: Automatically checks if your FastAPI backend is running at the configured URL. If you run the backend on a different port/host, you can edit it live in the sidebar and reconnect.
* **Investor Profile Switcher**: Select an investor (e.g., `INV002`) in the dropdown to load their complete status, linked plots, lease records, payment histories, service requests, and active complaints.
* **Plots List**: Displays the grid of available and allotted industrial plots.
* **Interactive FAQ**: Dynamic search across the FAQ database.
* **AI Assist (Chatbot)**: Type questions (e.g., "How do I renew my lease?") and get responses matching the database knowledge base.
