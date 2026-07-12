"""
app/api/interactions.py
------------------------------------------------------------------------------
HTTP layer. Every endpoint just validates input (via schemas.py) and hands
off to interaction_service.py — no business logic lives here.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi import HTTPException
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from app.config import settings
from app.database.models import get_db
from app.database import repository
from app.services import interaction_service
from app.schemas import (
    ChatRequest, ChatResponse,
    StructuredInteractionIn, InteractionOut, InteractionEditIn,
    ComplianceCheckIn, HCPPriorityOut,
)

router = APIRouter(prefix="/api", tags=["interactions"])


@router.get("/hcps")
def list_hcps(db: Session = Depends(get_db)):
    return [
        {"id": h.id, "name": h.name, "specialty": h.specialty, "hospital": h.hospital}
        for h in repository.list_hcps(db)
    ]


@router.get("/hcps/{hcp_id}/history")
def hcp_history(hcp_id: str, db: Session = Depends(get_db)):
    return interaction_service.get_hcp_history(db, hcp_id)


@router.get("/hcps/{hcp_id}/priority", response_model=HCPPriorityOut)
def hcp_priority(hcp_id: str, db: Session = Depends(get_db)):
    """Backs the Tier HCP Priority tool — call priority (A/B/C) derived
    from logged interaction history."""
    return interaction_service.get_hcp_priority(db, hcp_id)


@router.post("/interactions", response_model=InteractionOut)
def create_interaction(payload: StructuredInteractionIn, db: Session = Depends(get_db)):
    try:
        return interaction_service.create_structured_interaction(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/interactions/chat", response_model=ChatResponse)
def chat_log_interaction(payload: ChatRequest):
    return interaction_service.process_chat_message(payload)


@router.get("/interactions/{interaction_id}")
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    try:
        return interaction_service.get_interaction_detail(db, interaction_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.put("/interactions/{interaction_id}", response_model=InteractionOut)
def edit_interaction(interaction_id: str, payload: InteractionEditIn, db: Session = Depends(get_db)):
    try:
        return interaction_service.edit_interaction_record(db, interaction_id, payload)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/follow-ups")
def list_follow_ups(db: Session = Depends(get_db)):
    return interaction_service.list_follow_ups(db)


@router.post("/compliance-check")
def compliance_check(payload: ComplianceCheckIn):
    return interaction_service.run_compliance_check(payload.text)




@router.get("/llm-test")
def llm_test():
    try:
        llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0,
        )

        response = llm.invoke([
            HumanMessage(content="Say hello from Groq in one sentence.")
        ])

        return {
            "status": "success",
            "model": settings.GROQ_MODEL,
            "response": response.content,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))