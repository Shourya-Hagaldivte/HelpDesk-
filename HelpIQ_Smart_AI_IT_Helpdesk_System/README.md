# HelpIQ – Smart AI IT Helpdesk System

HelpIQ is a full-stack AI-powered enterprise IT helpdesk demo built for your business hackathon problem statement:

**Delays in Internal Technical Support Requests**

The app shows a clean, demo-ready flow:

**Submit Ticket → AI Classification → Smart Routing → MongoDB Storage → Live Dashboard Update → Analytics**

---

## What this project includes

- **React + Tailwind frontend**
  - Ticket submission page
  - Agent dashboard
  - Analytics dashboard
- **FastAPI backend**
  - `POST /ticket`
  - `GET /tickets`
  - `GET /tickets/{ticket_id}`
  - `PUT /ticket/{ticket_id}`
  - `GET /employees/{employee_id}`
  - `GET /analytics/summary`
  - `GET /health`
  - `WebSocket /ws/tickets`
- **MongoDB storage**
  - Stores historical mock tickets and newly created live tickets
- **OpenAI integration**
  - Structured AI ticket classification
  - AI suggested resolution steps
  - Graceful heuristic fallback when `OPENAI_API_KEY` is missing
- **Real dataset usage**
  - Uses the provided employee/helpdesk workbook converted into CSV seed files

---

## Folder structure

```text
HelpIQ_Smart_AI_IT_Helpdesk_System/
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── seed_data.py
│   ├── prompts.md
│   ├── data/
│   │   ├── employees.csv
│   │   ├── it_teams.csv
│   │   ├── tickets.csv
│   │   ├── ticket_reassignments.csv
│   │   ├── sla_targets.csv
│   │   └── technician_workload.csv
│   └── app/
│       ├── main.py
│       ├── api/routes/
│       ├── core/
│       ├── db/
│       ├── schemas/
│       ├── services/
│       └── utils/
└── frontend/
    ├── .env.example
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── index.html
    └── src/
        ├── api/
        ├── components/
        ├── hooks/
        ├── pages/
        ├── App.jsx
        ├── main.jsx
        └── index.css
```

---

## Core product logic

### 1) Ticket submission
Employee enters:
- `employee_id`
- `issue_description`

The backend loads employee context from the mock dataset:
- department
- location
- job level
- device OS

### 2) AI classification
The backend classifies each ticket into:
- Hardware
- Software
- Network
- Access
- Security

It also returns:
- urgency
- summary
- confidence score
- subcategory

### 3) Smart priority scoring
Priority is calculated using:
- urgency
- business impact keywords
- job level
- security sensitivity

Output:
- Low
- Medium
- High

### 4) Smart routing
Routing uses:
- issue category
- employee location
- employee device OS
- team specialization
- workload notes from technician dataset

Examples:
- `Network Team - Bangalore`
- `Mac Support - Hyderabad`
- `Access Management - Pune`

### 5) MongoDB storage
Every ticket stores:
- employee details
- issue description
- AI summary
- category
- subcategory
- assigned team
- priority
- status
- routing notes
- suggestion steps
- timestamps

### 6) Live dashboard updates
When a ticket is created or updated, the backend broadcasts a WebSocket event.
The React dashboard refreshes instantly.

### 7) Analytics dashboard
Includes:
- tickets by category
- tickets by department
- priority distribution
- status mix
- recent ticket trend
- SLA-at-risk count

---

## Sample MongoDB ticket schema

```json
{
  "_id": "ObjectId(...)",
  "ticket_id": "HLP-10001",
  "employee_id": "EMP-10004",
  "employee": {
    "employee_id": "EMP-10004",
    "department": "Engineering",
    "location": "Bangalore",
    "job_level": "Junior",
    "primary_device_os": "Mac"
  },
  "issue_description": "VPN is not working and I have a client demo in 30 minutes.",
  "ai_summary": "Employee is blocked by a VPN connectivity issue before a client meeting.",
  "category": "Network",
  "subcategory": "VPN Issue",
  "urgency": "High",
  "priority": "High",
  "assigned_team": "Network Team - Bangalore",
  "assigned_base_team": "Network Team",
  "status": "Open",
  "classification_confidence": 0.94,
  "classification_source": "openai",
  "suggestion_source": "openai",
  "suggested_resolution_steps": [
    "Confirm internet connectivity and reconnect the VPN client.",
    "Clear cached credentials and retry SSO authentication.",
    "Validate VPN access group membership for the employee account."
  ],
  "routing_notes": [
    "Matched issue category to base team: Network Team",
    "Routed to employee location queue: Bangalore",
    "Considered employee OS: Mac"
  ],
  "sla_target_hours": 8,
  "source": "live",
  "created_at": "2026-03-17T10:00:00Z",
  "updated_at": "2026-03-17T10:00:00Z",
  "assigned_at": "2026-03-17T10:00:00Z",
  "resolved_at": null
}
```

---

## Backend local setup

From the `backend/` folder:

```bash
python -m venv .venv
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env` from `.env.example` and set values:

```env
MONGO_URL=mongodb://localhost:27017
MONGO_DB_NAME=helpiq
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-5-mini
SEED_ON_STARTUP=true
BACKEND_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Run MongoDB locally, then start the API:

```bash
uvicorn app.main:app --reload
```

Optional manual seeding:

```bash
python seed_data.py
```

---

## Frontend local setup

From the `frontend/` folder:

```bash
npm install
```

Create `.env` from `.env.example`:

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws/tickets
```

Start the frontend:

```bash
npm run dev
```

---

## Demo script for judges

1. Open the **Submit Ticket** page.
2. Enter a valid employee ID such as `EMP-10004`.
3. Submit an issue like:
   - `VPN is not working, urgent, I have a client meeting in 30 minutes and cannot access internal dashboards.`
4. Show the AI output:
   - category
   - priority
   - assigned team
   - suggested steps
5. Open **Agent Dashboard** and show the ticket appearing live.
6. Update status to **In Progress** or **Resolved**.
7. Open **Analytics** and show the charts update.

---

## Why this looks strong in a hackathon

- It solves a real enterprise bottleneck, not just a UI problem
- It combines AI + business logic + operations visibility
- It uses real employee context and workload-aware routing
- It demonstrates a complete end-to-end enterprise workflow
- It remains practical even without complex auth/deployment work

---

## Notes

- If `OPENAI_API_KEY` is not provided, HelpIQ still works using a solid heuristic fallback for classification and suggestions.
- Historical mock tickets are seeded from your provided workbook so the dashboard looks realistic on first run.
- Authentication is intentionally skipped to keep the hackathon demo focused and fast.
