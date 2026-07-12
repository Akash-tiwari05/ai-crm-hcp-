"""
app/services/interaction_service.py
------------------------------------------------------------------------------
Business logic layer. The API layer (api/interactions.py) stays thin and
just translates HTTP <-> service calls; all orchestration between the
database (repository.py) and the agent (graph.py / tools.py) happens here.
"""

import datetime as dt
from sqlalchemy.orm import Session

from app.database import repository
from app.agents.graph import agent_graph
from app.agents.tools import (
    schedule_follow_up_tool,
    evaluate_compliance_tool,
    tier_hcp_priority_tool,
)
from app.schemas import (
    ChatRequest, ChatResponse, ExtractedRecord,
    StructuredInteractionIn, InteractionOut, InteractionEditIn,
    HCPPriorityOut,
)


def process_chat_message(payload: ChatRequest) -> ChatResponse:
    """Runs the LangGraph agent on a rep's chat message and returns its
    reply plus a proposed structured record (if the intent was log/edit)."""
    result = agent_graph.invoke({
        "message": payload.message,
        "known_hcps": [h.model_dump() for h in payload.known_hcps],
    })
    extracted = result.get("extracted_record")
    return ChatResponse(
        reply=result.get("reply", ""),
        intent=result.get("intent", "unclear"),
        extracted_record=ExtractedRecord(**extracted) if extracted else None,
    )


def create_structured_interaction(db: Session, payload: StructuredInteractionIn) -> InteractionOut:
    """Saves a structured-form interaction, running a compliance check on
    the notes first and auto-scheduling a follow-up if requested."""
    hcp = repository.get_hcp(db, payload.hcpId)
    if not hcp:
        raise ValueError("Unknown HCP id")

    compliance = evaluate_compliance_tool(payload.notes) if payload.notes else {"flagged": False}

    try:
        occurred_at = dt.datetime.fromisoformat(payload.date)
    except ValueError:
        occurred_at = dt.datetime.utcnow()

    record = repository.create_interaction(
        db,
        hcp_id=hcp.id,
        hcp_name_raw=hcp.name,
        interaction_type=payload.interactionType,
        occurred_at=occurred_at,
        products_discussed=payload.productsDiscussed,
        samples_provided=payload.samplesProvided,
        sentiment=payload.sentiment,
        notes=payload.notes,
        follow_up_needed=payload.followUpNeeded,
        source="form",
    )

    if payload.followUpNeeded:
        schedule_follow_up_tool(
            db, record.id,
            note=f"Follow up on {payload.interactionType.lower()} with {hcp.name}",
        )

    status = "saved" if not compliance.get("flagged") else "saved_with_compliance_flag"
    return InteractionOut(id=record.id, status=status)


def edit_interaction_record(db: Session, interaction_id: str, payload: InteractionEditIn) -> InteractionOut:
    patch = {k: v for k, v in payload.model_dump().items() if v is not None}
    record = repository.update_interaction(db, interaction_id, patch)
    if not record:
        raise LookupError("Interaction not found")
    return InteractionOut(id=record.id, status="updated")


def get_interaction_detail(db: Session, interaction_id: str) -> dict:
    import json
    record = repository.get_interaction(db, interaction_id)
    if not record:
        raise LookupError("Interaction not found")
    return {
        "id": record.id,
        "hcpId": record.hcp_id,
        "hcpName": record.hcp_name_raw,
        "interactionType": record.interaction_type,
        "occurredAt": record.occurred_at.isoformat(),
        "productsDiscussed": record.products_discussed,
        "samplesProvided": record.samples_provided,
        "sentiment": record.sentiment,
        "notes": record.notes,
        "followUpNeeded": record.follow_up_needed,
        "source": record.source,
        "editHistory": json.loads(record.edit_history) if record.edit_history else [],
    }


def get_hcp_history(db: Session, hcp_id: str) -> list[dict]:
    records = repository.list_interactions_for_hcp(db, hcp_id)
    return [
        {
            "id": r.id,
            "type": r.interaction_type,
            "date": r.occurred_at.isoformat(),
            "products": r.products_discussed,
            "sentiment": r.sentiment,
            "notes": r.notes,
        }
        for r in records
    ]


def get_hcp_priority(db: Session, hcp_id: str) -> HCPPriorityOut:
    result = tier_hcp_priority_tool(db, hcp_id)
    return HCPPriorityOut(**result)


def list_follow_ups(db: Session) -> list[dict]:
    return [
        {
            "id": f.id,
            "interactionId": f.interaction_id,
            "dueDate": f.due_date.isoformat(),
            "note": f.note,
            "done": f.done,
        }
        for f in repository.list_follow_ups(db)
    ]


def run_compliance_check(text: str) -> dict:
    return evaluate_compliance_tool(text)