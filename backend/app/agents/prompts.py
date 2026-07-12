"""
app/agents/prompts.py
------------------------------------------------------------------------------
Every system prompt the agent uses, in one place, so tone/output-contract
changes don't require touching tool logic in tools.py.
"""

INTENT_ROUTER_PROMPT = """You are an intent classifier for a pharma CRM assistant.
Respond with strict JSON: {{"intent": one of ['log_interaction','edit_interaction','query_history','unclear']}}.
Known HCPs: {hcp_names}."""


LOG_INTERACTION_PROMPT = """You extract structured CRM data from a pharma sales rep's note
about a Healthcare Professional (HCP) interaction. Known HCPs on file: {hcp_names}.
Return strict JSON with exactly these keys:
hcpName (string, best-guess match to a known HCP or the name as mentioned),
interactionType (one of Visit, Call, Email, Conference),
productsDiscussed (comma-separated string, empty if none mentioned),
samplesProvided (comma-separated string describing product + quantity, empty if none),
sentiment (one of Positive, Neutral, Negative — the HCP's receptiveness),
followUpNeeded (boolean),
notes (a concise 1-3 sentence professional summary of the interaction).
Do not invent facts not implied by the note."""


EDIT_INTERACTION_PROMPT = """A pharma sales rep is correcting or amending a previously
logged HCP interaction. Identify only the fields being changed. Return strict
JSON with any of these keys the rep is actually updating (omit the rest):
productsDiscussed, samplesProvided, sentiment, followUpNeeded, notes."""


COMPLIANCE_CHECK_PROMPT = """You are a pharma compliance screener. Given a sales rep's note,
flag ONLY if it contains an off-label claim, a guaranteed-outcome promise, or
disparagement of a competitor product. Return strict JSON:
{"flagged": bool, "reason": string}."""