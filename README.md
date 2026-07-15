# AI-First CRM — HCP Interaction App

A CRM app for field reps that uses conversational AI to populate HCP interaction records.

## Stack

- Frontend: React, Redux Toolkit, Vite
- Backend: Python, FastAPI, SQLAlchemy
- AI: Groq LLM, LangGraph agent
- Database: SQLite (default)

## Folder Structure

```
lang-chain/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── api/routes.py
│   │   ├── models/
│   │   ├── schemas/
│   │   └── agent/
│   │       ├── graph.py
│   │       └── tools.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm
- Groq API key from https://console.groq.com

## Environment

Copy the example env file:

```powershell
cd backend
copy .env.example .env
```

Edit `backend/.env`:

```text
GROQ_API_KEY=gsk_your_actual_key_here
DATABASE_URL=sqlite:///./hcp_crm.db
```

## Setup

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend

```powershell
cd frontend
npm install
```

## Run

Start backend:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Start frontend:

```powershell
cd frontend
npm run dev
```

Open the app at: http://localhost:3000

## What the App Does

- Lets you choose an HCP
- Accepts natural language chat input
- Uses AI to fill interaction form fields
- Saves interactions through the backend API

## AI Tools

- `log_interaction` — record a new interaction
- `edit_interaction` — update interaction details
- `get_hcp_profile` — fetch HCP data
- `search_interactions` — query past interactions
- `schedule_follow_up` — set follow-up date and notes
- `summarize_interaction` — summarize raw notes

## API Endpoints

| Method | Endpoint                 | Purpose |
| ------ | ------------------------ | ------- |
| GET    | `/api/hcps`              | List all HCPs |
| GET    | `/api/hcps/{id}`         | Get HCP profile |
| POST   | `/api/hcps`              | Create HCP |
| GET    | `/api/interactions`      | List interactions |
| POST   | `/api/interactions`      | Log interaction |
| PUT    | `/api/interactions/{id}` | Edit interaction |
| POST   | `/api/chat`              | Chat with AI agent |

## Notes

- Backend reads `backend/.env`
- `.gitignore` should exclude `.env`, `venv`, and `node_modules`
- Backend port: 8000, frontend port: 3000
