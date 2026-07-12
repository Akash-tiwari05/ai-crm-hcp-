# AI-First CRM: HCP Log Interaction Module (Technical Submission)

An AI-native Customer Relationship Management (CRM) module designed for life sciences field representatives to log, analyze, and manage Healthcare Professional (HCP) interactions. This repository contains the complete frontend and backend code, built with zero human-written code using advanced LLM reasoning.

## 🚀 System Architecture Overview

This project bridges structured medical compliance with conversational flexibility through a dual-input architecture.

*   **Frontend:** React UI styled with the Google Inter font family, utilizing Redux for robust global state management.
*   **Backend:** High-performance Python backend powered by FastAPI.
*   **AI Agent Layer:** Stateful multi-turn orchestration using LangGraph.
*   **LLMs (Groq API):** `gemma2-9b-it` for real-time extraction/chat and `llama-3.3-70b-versatile` for deep medical context processing.
*   **Database:** Structured MySQL / PostgreSQL relational storage.

*   ## Architecture

```
React + Redux
       │
       ▼
Axios REST API
       │
       ▼
FastAPI
       │
       ▼
LangGraph Agent
       │
 ┌─────┼─────────────┐
 │     │             │
 ▼     ▼             ▼
Tools  LLM      Repository
       │             │
       └──────┬──────┘
              ▼
        PostgreSQL
```


---

## 🤖 LangGraph Agent & System Tools

The LangGraph agent acts as an autonomous mediator between the field representative and the database. It interprets unstructured speech or text, extracts compliant clinical entities, and maps them to medical CRM schemas.

The agent is equipped with five (5) programmatic tools to assist sales activities:

1.  **Log Interaction (Mandatory):** Captures conversational voice/text notes. Uses the LLM to automatically extract entities (HCP Name, Clinic, Products Discussed, Samples Requested) and generates a concise clinical summary.
2.  **Edit Interaction (Mandatory):** Allows the representative to modify previously logged interaction data via conversational corrections (e.g., *"Change the sample requested to 10 units instead of 5"*).
3.  **HCP Profile Lookup:** Fetches historical interaction data, prescription trends, and preference signals for a specific HCP prior to a meeting.
4.  **Compliance Guard:** Scans interaction logs against medical regulatory compliance boundaries (e.g., anti-kickback statutes, off-label promotion flags) before finalizing entries.
5.  **Follow-up Scheduler:** Automatically parses action items from the conversation (e.g., *"Send clinical trial data next Thursday"*) and injects them into the CRM calendar.

---

## ⚙️ Tech Stack & Dependencies

### Frontend
- **Framework:** React (v18+)
- **State Management:** Redux Toolkit
- **Typography:** Google Inter Font
- **Styling:** Tailwind CSS / CSS Modules

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Agent Orchestration:** LangGraph & LangChain
- **Inference Gateway:** Groq Cloud API
- **ORM:** SQLAlchemy API

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.11+
- Node.js v18+
- Groq API Key (Sign up at [Groq Console](https://console.groq.com/docs/models))
- PostgreSQL or MySQL Instance

### 1. Backend Setup (FastAPI & LangGraph)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt

# Configure Environment Variables
cp .env.example .env
# Edit .env to add your GROQ_API_KEY and DATABASE_URL

# Run the server
uvicorn main:app --reload
```

### 2. Frontend Setup (React & Redux)
```bash
cd frontend
npm install

# Run the development server
npm start
```

---

## 💡 AI-Generation Transparency
In compliance with the assignment guidelines, 100% of the codebase, system prompts, and configuration architectures in this repository were synthesized utilizing **Gemini 2.5 Pro** and **ChatGPT 5.0** under rigorous prompt engineering parameters. Zero human code was written.
