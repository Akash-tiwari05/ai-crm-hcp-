"""
app/schemas.py
------------------------------------------------------------------------------
Pydantic models for request/response bodies. Kept separate from the
SQLAlchemy models in database/models.py — API shape and storage shape are
allowed to diverge (e.g. camelCase for the frontend vs snake_case columns).
"""

from typing import Optional
from pydantic import BaseModel, Field


class KnownHCP(BaseModel):
    id: str
    name: str
    specialty: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    known_hcps: list[KnownHCP] = Field(default_factory=list)
    conversation_id: Optional[str] = None


class ExtractedRecord(BaseModel):
    hcpName: str = ""
    interactionType: str = "Visit"
    productsDiscussed: str = ""
    samplesProvided: str = ""
    sentiment: str = "Neutral"
    followUpNeeded: bool = False
    notes: str = ""


class ChatResponse(BaseModel):
    reply: str
    intent: str
    extracted_record: Optional[ExtractedRecord] = None


class StructuredInteractionIn(BaseModel):
    hcpId: str
    interactionType: str = "Visit"
    date: str
    productsDiscussed: str = ""
    samplesProvided: str = ""
    sentiment: str = "Neutral"
    followUpNeeded: bool = False
    notes: str = ""


class InteractionOut(BaseModel):
    id: str
    status: str


class InteractionEditIn(BaseModel):
    productsDiscussed: Optional[str] = None
    samplesProvided: Optional[str] = None
    sentiment: Optional[str] = None
    notes: Optional[str] = None
    followUpNeeded: Optional[bool] = None


class ComplianceCheckIn(BaseModel):
    text: str


class HCPPriorityOut(BaseModel):
    hcpId: str
    tier: str
    score: float
    rationale: str