# AI-First CRM – Frontend

React frontend for the AI-First CRM HCP Module.

The frontend provides a clean user interface that allows pharmaceutical representatives to log Healthcare Professional (HCP) interactions using either a structured form or a conversational AI chat interface.

---

## Technology Stack

- React (Vite)
- Redux Toolkit
- Axios
- CSS
- Google Inter Font

---

## Folder Structure

```
src/

api/
client.js

components/
ThemeToggle.jsx

features/
chat/
ChatPanel.jsx

form/
StructuredForm.jsx

redux/
store.js
interactionSlice.js

styles/
theme.css

App.jsx
main.jsx
```

---

## Features

- Structured Interaction Form
- AI Chat Interface
- Dark / Light Theme
- Redux State Management
- Responsive Layout
- API Integration
- AI Generated Interaction Preview

---

## State Management

Redux Toolkit manages:

- Current Interaction
- Extracted AI Response
- Loading State
- Error Handling

---

## API Integration

Axios is used for communication with the FastAPI backend.

Example endpoints:

```
GET /api/hcps

POST /api/interactions

POST /api/interactions/chat

PUT /api/interactions/{id}

GET /api/follow-ups
```

---

## Installation

```
npm install
```

Run development server

```
npm run dev
```

Application runs at

```
http://localhost:5173
```

---

## Build

```
npm run build
```

---

## Preview Production Build

```
npm run preview
```

---

## UI Components

- Theme Toggle
- Chat Panel
- Structured Form
- AI Response Preview

---

## Frontend Workflow

```
User

↓

React Components

↓

Redux Store

↓

Axios

↓

FastAPI Backend
```
