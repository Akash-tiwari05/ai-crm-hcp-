"""
app/agents/tools.py
------------------------------------------------------------------------------
The five tools the LangGraph agent uses for HCP-related sales activities:

    1. log_interaction_tool      — free text -> structured interaction record
    2. edit_interaction_tool     — free text -> partial patch on a logged record
    3. evaluate_compliance_tool  — flags off-label / promissory / competitor claims
    4. schedule_follow_up_tool   — creates a reminder tied to an interaction
    5. tier_hcp_priority_tool    — ranks an HCP's call priority from interaction history

Tools 1–2 are LLM-backed and driven by the conversational graph (see graph.py).
Tool 3 is LLM-backed but invoked directly from the API/service layer, not the
chat graph, since compliance screening happens at save-time regardless of
which mode (form or chat) produced the note. Tools 4–5 are deterministic —
they read/write the database rather than calling the LLM, since scheduling
and priority scoring should be auditable and reproducible, not subject to
model variance.

Every Groq call goes through call_llm() below, which is the single choke
point for the primary/fallback model retry on quota errors.
"""

import re
import json
import datetime as dt
from typing import Optional
from sqlalchemy.orm import Session

from app.config import settings
from app.database import repository
from app.database.models import FollowUp
from app.agents import prompts

try:
    from groq import Groq
except ImportError:
    Groq = None

_groq_client = Groq(api_key=settings.GROQ_API_KEY) if settings.llm_enabled and Groq else None

if not settings.llm_enabled:
    print(
        "[startup] GROQ_API_KEY not set — agent tools running in rule-based "
        "fallback mode. Set GROQ_API_KEY in .env to enable gemma2-9b-it extraction."
    )


# ============================================================================
# LLM helper
# ============================================================================

def call_llm(system_prompt: str, user_prompt: str, json_mode: bool = True) -> str:
    """Calls Groq with a primary/fallback model pair. On free-tier quota
    exhaustion (429 RESOURCE_EXHAUSTED) it retries once against
    GROQ_FALLBACK_MODEL before raising, so a single busy moment on
    gemma2-9b-it doesn't hard-fail the request."""
    if not settings.llm_enabled or _groq_client is None:
        raise RuntimeError("LLM not configured")

    def _attempt(model: str) -> str:
        kwargs = dict(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=600,
        )
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        completion = _groq_client.chat.completions.create(**kwargs)
        return completion.choices[0].message.content

    try:
        return _attempt(settings.GROQ_MODEL)
    except Exception as first_err:
        msg = str(first_err).lower()
        if "429" in msg or "rate" in msg or "quota" in msg:
            try:
                return _attempt(settings.GROQ_FALLBACK_MODEL)
            except Exception as second_err:
                raise RuntimeError(
                    f"LLM call failed on both models: {first_err} / {second_err}"
                ) from second_err
        raise RuntimeError(f"LLM call failed: {first_err}") from first_err


# ============================================================================
# Rule-based fallbacks (used only when GROQ_API_KEY isn't set, so the whole
# app is still testable end-to-end before you have a key)
# ============================================================================

_SENTIMENT_WORDS = {
    "Positive": ["interested", "great", "positive", "enthusiastic", "impressed", "happy"],
    "Negative": ["not interested", "declined", "busy", "annoyed", "negative", "unhappy"],
}
_TYPE_WORDS = {
    "Call": ["call", "phone", "dialed"],
    "Email": ["email", "e-mail", "mailed"],
    "Conference": ["conference", "seminar", "event", "booth"],
}
_RISKY_PHRASES = ["guarantee", "cures", "better than", "off-label", "no side effects"]


def _rule_based_log_extract(message: str, known_hcps: list[dict]) -> dict:
    lower = message.lower()

    hcp_name = ""
    for h in known_hcps:
        if h["name"].lower().split()[-1] in lower or h["name"].lower() in lower:
            hcp_name = h["name"]
            break

    interaction_type = "Visit"
    for t, words in _TYPE_WORDS.items():
        if any(w in lower for w in words):
            interaction_type = t
            break

    sentiment = "Neutral"
    for s, words in _SENTIMENT_WORDS.items():
        if any(w in lower for w in words):
            sentiment = s
            break

    samples_match = re.search(r"(\d+)\s+(sample|samples|unit|units)\b", lower)
    samples = f"{samples_match.group(1)} units" if samples_match else ""

    follow_up = any(w in lower for w in ["follow up", "follow-up", "next visit", "call back"])

    return {
        "hcpName": hcp_name,
        "interactionType": interaction_type,
        "productsDiscussed": "",
        "samplesProvided": samples,
        "sentiment": sentiment,
        "followUpNeeded": follow_up,
        "notes": message.strip(),
    }


# ============================================================================
# Tool 1: Log Interaction
# ============================================================================

def log_interaction_tool(message: str, known_hcps: list[dict]) -> dict:
    """Converts a rep's free-text account of an HCP interaction into the
    CRM's structured schema. Performs entity extraction (HCP, products,
    samples), classification (interaction type, sentiment), and
    summarization (condensed notes) in a single LLM call. Returns a proposed
    record — this tool never writes to the database; the caller (chat graph
    -> API -> frontend) is responsible for having the rep confirm it first."""
    hcp_names = ", ".join(h["name"] for h in known_hcps) or "none on file"

    if not settings.llm_enabled:
        return _rule_based_log_extract(message, known_hcps)

    system = prompts.LOG_INTERACTION_PROMPT.format(hcp_names=hcp_names)
    try:
        raw = call_llm(system, message)
        return json.loads(raw)
    except Exception:
        return _rule_based_log_extract(message, known_hcps)


# ============================================================================
# Tool 2: Edit Interaction
# ============================================================================

def edit_interaction_tool(message: str) -> dict:
    """Identifies only the fields a rep is changing in a follow-up message
    (e.g. "actually make the sentiment positive") and returns a patch dict.
    The caller applies the patch via repository.update_interaction, which
    keeps the pre-edit version in edit_history for audit purposes — pharma
    HCP interaction logs are subject to regulatory review, so silent
    overwrites aren't acceptable."""
    if not settings.llm_enabled:
        return {"notes": message.strip()}

    try:
        raw = call_llm(prompts.EDIT_INTERACTION_PROMPT, message)
        return json.loads(raw)
    except Exception:
        return {"notes": message.strip()}


# ============================================================================
# Tool 3: Evaluate Compliance
# ============================================================================

def evaluate_compliance_tool(text: str) -> dict:
    """Screens a logged note for off-label claims, guaranteed-outcome
    promises, or competitor disparagement before it's saved. Flags rather
    than blocks — the final call on what's compliant stays with a human
    compliance reviewer; this tool's job is to surface risk, not gatekeep."""
    if not settings.llm_enabled:
        hit = next((t for t in _RISKY_PHRASES if t in text.lower()), None)
        return {
            "flagged": bool(hit),
            "reason": f"contains risky phrase: '{hit}'" if hit else "no issues detected (rule-based check)",
        }

    try:
        raw = call_llm(prompts.COMPLIANCE_CHECK_PROMPT, text)
        return json.loads(raw)
    except Exception:
        return {"flagged": False, "reason": "compliance check unavailable"}


# ============================================================================
# Tool 4: Schedule Follow-up
# ============================================================================

def schedule_follow_up_tool(
    db: Session, interaction_id: str, note: str, due_in_days: int = 7
) -> FollowUp:
    """Creates a reminder tied to a logged interaction. Deterministic and
    DB-backed rather than LLM-backed — scheduling logic should be
    predictable, not subject to model variance. Triggered automatically
    whenever followUpNeeded is set on a saved interaction, or invoked
    manually by a rep."""
    due_date = dt.datetime.utcnow() + dt.timedelta(days=due_in_days)
    return repository.create_follow_up(db, interaction_id, due_date, note)


# ============================================================================
# Tool 5: Tier HCP Priority
# ============================================================================

def tier_hcp_priority_tool(db: Session, hcp_id: str) -> dict:
    """Ranks an HCP's call priority (A/B/C) from their logged interaction
    history, so reps know who to prioritize this week. Deterministic
    scoring — not LLM-backed — for the same reason as scheduling: sales
    targeting decisions should be explainable and reproducible.

    Scoring (0-100):
      - Recency: an interaction within the last 30 days scores higher than
        one 90+ days old.
      - Frequency: more logged interactions -> more engaged relationship.
      - Sentiment: positive interactions weigh more than neutral/negative.

    Tiers:  A (score >= 70) — prioritize this week
            B (40 <= score < 70) — maintain regular cadence
            C (score < 40) — low engagement, re-evaluate targeting
    """
    hcp = repository.get_hcp(db, hcp_id)
    if not hcp:
        return {"hcpId": hcp_id, "tier": "C", "score": 0.0, "rationale": "HCP not found."}

    interactions = repository.list_interactions_for_hcp(db, hcp_id)
    if not interactions:
        return {
            "hcpId": hcp_id,
            "tier": "C",
            "score": 0.0,
            "rationale": "No interactions logged yet — no engagement signal.",
        }

    now = dt.datetime.utcnow()
    most_recent = max(i.occurred_at for i in interactions)
    days_since_last = (now - most_recent).days

    recency_score = max(0, 40 - days_since_last)  # up to 40 pts, decays to 0 by day 40
    frequency_score = min(30, len(interactions) * 5)  # up to 30 pts

    sentiment_weights = {"Positive": 1.0, "Neutral": 0.5, "Negative": 0.0}
    avg_sentiment = sum(sentiment_weights.get(i.sentiment, 0.5) for i in interactions) / len(interactions)
    sentiment_score = avg_sentiment * 30  # up to 30 pts

    score = round(recency_score + frequency_score + sentiment_score, 1)

    if score >= 70:
        tier = "A"
    elif score >= 40:
        tier = "B"
    else:
        tier = "C"

    rationale = (
        f"{len(interactions)} interaction(s) logged, most recent {days_since_last} day(s) ago, "
        f"average sentiment weight {avg_sentiment:.2f}. Composite score {score}/100."
    )

    return {"hcpId": hcp_id, "tier": tier, "score": score, "rationale": rationale}