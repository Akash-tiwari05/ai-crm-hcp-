"""
app/database/repository.py
------------------------------------------------------------------------------
Repository pattern: every direct DB query lives here. Service and API layers
never construct SQLAlchemy queries themselves — they call these functions.
This keeps the persistence layer swappable and easy to unit test in
isolation from FastAPI/LangGraph.
"""

import json
import datetime as dt
from typing import Optional
from sqlalchemy.orm import Session

from app.database.models import HCP, Interaction, FollowUp


# ---- HCPs ------------------------------------------------------------------

def list_hcps(db: Session) -> list[HCP]:
    return db.query(HCP).all()


def get_hcp(db: Session, hcp_id: str) -> Optional[HCP]:
    return db.query(HCP).filter(HCP.id == hcp_id).first()


# ---- Interactions ------------------------------------------------------------

def create_interaction(db: Session, **fields) -> Interaction:
    record = Interaction(**fields)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_interaction(db: Session, interaction_id: str) -> Optional[Interaction]:
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


def list_interactions_for_hcp(db: Session, hcp_id: str) -> list[Interaction]:
    return (
        db.query(Interaction)
        .filter(Interaction.hcp_id == hcp_id)
        .order_by(Interaction.occurred_at.desc())
        .all()
    )


def update_interaction(db: Session, interaction_id: str, patch: dict) -> Optional[Interaction]:
    """Applies a partial update and appends the pre-edit snapshot to
    edit_history for auditability, before committing."""
    record = get_interaction(db, interaction_id)
    if not record:
        return None

    previous_snapshot = {
        "productsDiscussed": record.products_discussed,
        "samplesProvided": record.samples_provided,
        "sentiment": record.sentiment,
        "notes": record.notes,
        "followUpNeeded": record.follow_up_needed,
        "edited_at": record.edited_at.isoformat() if record.edited_at else None,
    }
    history = json.loads(record.edit_history) if record.edit_history else []
    history.append(previous_snapshot)
    record.edit_history = json.dumps(history)

    field_map = {
        "productsDiscussed": "products_discussed",
        "samplesProvided": "samples_provided",
        "sentiment": "sentiment",
        "notes": "notes",
        "followUpNeeded": "follow_up_needed",
    }
    for api_field, column in field_map.items():
        if patch.get(api_field) is not None:
            setattr(record, column, patch[api_field])

    record.edited_at = dt.datetime.utcnow()
    db.commit()
    db.refresh(record)
    return record


# ---- Follow-ups --------------------------------------------------------------

def create_follow_up(db: Session, interaction_id: str, due_date: dt.datetime, note: str) -> FollowUp:
    fu = FollowUp(interaction_id=interaction_id, due_date=due_date, note=note)
    db.add(fu)
    db.commit()
    db.refresh(fu)
    return fu


def list_follow_ups(db: Session) -> list[FollowUp]:
    return db.query(FollowUp).order_by(FollowUp.due_date.asc()).all()