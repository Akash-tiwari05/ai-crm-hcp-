# AI-First CRM – Backend

FastAPI backend for the AI-First CRM HCP Module.

The backend exposes REST APIs for Healthcare Professional interaction management and integrates LangGraph with a Large Language Model to provide AI-powered CRM capabilities.

---

## Technology Stack

- FastAPI
- LangGraph
- Groq LLM
- SQLAlchemy
- PostgreSQL
- Pydantic

---

## Folder Structure

```
app/

api/
agents/
database/
schemas/
services/

config.py

main.py
```

---

## Features

- REST APIs
- LangGraph Agent
- AI Interaction Logging
- Interaction Editing
- Compliance Validation
- Follow-up Scheduling
- HCP Priority Classification
- PostgreSQL Integration

---

## LangGraph Workflow

```
START

↓

Receive User Prompt

↓

Intent Detection

↓

Tool Selection

↓

LLM Processing

↓

Database Operation

↓

Return Response

↓

END
```

---

## LangGraph Tools

### Log Interaction Tool

Extracts structured interaction data from natural language.

---

### Edit Interaction Tool

Updates an existing CRM interaction.

---

### Compliance Tool

Validates interaction against business compliance rules.

---

### Follow-up Tool

Schedules future HCP interactions.

---

### Priority Tool

Assigns interaction priority based on CRM rules.

---

## API Endpoints

### HCP

```
GET /api/hcps

GET /api/hcps/{id}/history

GET /api/hcps/{id}/priority
```

---

### Interactions

```
POST /api/interactions

POST /api/interactions/chat

GET /api/interactions/{id}

PUT /api/interactions/{id}
```

---

### Follow-up

```
GET /api/follow-ups
```

---

### Compliance

```
POST /api/compliance-check
```

---

## Database

SQLAlchemy ORM is used for database operations.

Main entities include:

- HCP
- Interaction
- FollowUp

---

## Installation

Create virtual environment

```
python -m venv venv
```

Activate environment

Windows

```
venv\Scripts\activate
```

Install dependencies

```
pip install -r requirements.txt
```

Create environment file

```
cp .env.example .env
```

Configure

```
DATABASE_URL=

GROQ_API_KEY=

GROQ_MODEL=
```

Run server

```
uvicorn app.main:app --reload
```

Backend

```
http://localhost:8000
```

Swagger

```
http://localhost:8000/docs
```

---

## Backend Architecture

```
Client

↓

FastAPI

↓

Service Layer

↓

LangGraph

↓

Repository

↓

SQLAlchemy

↓

PostgreSQL
```

---

## Future Improvements

- Authentication
- Role-Based Access Control
- Docker Support
- Redis Caching
- Background Tasks
- Monitoring & Logging
- CI/CD Pipeline