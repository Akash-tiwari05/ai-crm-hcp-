// src/features/chat/ChatPanel.jsx
// -----------------------------------------------------------------------------
// Conversational logging mode. Sends the rep's free text to the backend's
// LangGraph agent (POST /api/interactions/chat), which routes it through
// log_interaction_tool or edit_interaction_tool and returns a proposed
// record. The rep must confirm (ExtractedRecordCard below) before anything
// is actually saved — the agent never writes to the CRM directly.
// -----------------------------------------------------------------------------

import React, { useEffect, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  addChatMessage,
  updateChatDraft,
  setChatStatus,
  setExtractedRecord,
  updateExtractedField,
  confirmExtractedRecord,
  discardExtractedRecord,
} from '../../redux/interactionSlice';
import { sendChatMessage } from '../../api/client';

function Field({ label, htmlFor, children }) {
  return (
    <div className="field">
      <label htmlFor={htmlFor}>{label}</label>
      {children}
    </div>
  );
}

function ExtractedRecordCard() {
  const dispatch = useDispatch();
  const record = useSelector((s) => s.interaction.chat.extractedRecord);
  if (!record) return null;

  const set = (field) => (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    dispatch(updateExtractedField({ field, value }));
  };

  return (
    <div className="extracted-card">
      <div className="extracted-card__header">
        <span className="extracted-card__label">Extracted by agent — review before saving</span>
      </div>

      <div className="grid-2">
        <Field label="HCP" htmlFor="ex-hcp">
          <input id="ex-hcp" type="text" value={record.hcpName || ''} onChange={set('hcpName')} />
        </Field>
        <Field label="Interaction type" htmlFor="ex-type">
          <input id="ex-type" type="text" value={record.interactionType || ''} onChange={set('interactionType')} />
        </Field>
        <Field label="Products discussed" htmlFor="ex-products">
          <input id="ex-products" type="text" value={record.productsDiscussed || ''} onChange={set('productsDiscussed')} />
        </Field>
        <Field label="Sentiment" htmlFor="ex-sentiment">
          <input id="ex-sentiment" type="text" value={record.sentiment || ''} onChange={set('sentiment')} />
        </Field>
      </div>

      <Field label="Summary" htmlFor="ex-summary">
        <textarea id="ex-summary" rows={3} value={record.notes || ''} onChange={set('notes')} />
      </Field>

      <div className="panel__actions">
        <button className="btn btn--ghost" onClick={() => dispatch(discardExtractedRecord())}>
          Discard
        </button>
        <button className="btn btn--primary" onClick={() => dispatch(confirmExtractedRecord())}>
          Confirm & Save
        </button>
      </div>
    </div>
  );
}

export default function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, draft, status, extractedRecord } = useSelector((s) => s.interaction.chat);
  const hcps = useSelector((s) => s.interaction.hcps);
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight });
  }, [messages]);

  const handleSend = async () => {
    const text = draft.trim();
    if (!text) return;
    dispatch(addChatMessage({ role: 'rep', text }));
    dispatch(updateChatDraft(''));
    dispatch(setChatStatus('sending'));
    try {
      const { reply, extracted_record: extractedRecordResp } = await sendChatMessage(text, hcps);
      dispatch(addChatMessage({ role: 'agent', text: reply }));
      if (extractedRecordResp) dispatch(setExtractedRecord(extractedRecordResp));
      dispatch(setChatStatus('idle'));
    } catch (err) {
      dispatch(
        addChatMessage({
          role: 'agent',
          text: 'Could not reach the agent backend. Start the FastAPI server (backend/app/main.py) and try again.',
        })
      );
      dispatch(setChatStatus('error'));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="panel">
      <div className="chat-log" ref={scrollRef}>
        {messages.length === 0 && (
          <p className="chat-empty">
            Describe the interaction in your own words — for example: "Met Dr. Rao this morning,
            discussed CardioMax dosing for elderly patients, left 2 samples, she wants efficacy
            data before next visit."
          </p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble chat-bubble--${m.role}`}>
            <span className="chat-bubble__role">{m.role === 'rep' ? 'You' : 'Agent'}</span>
            <p>{m.text}</p>
          </div>
        ))}
        {status === 'sending' && <p className="chat-empty">Agent is processing…</p>}
      </div>

      <ExtractedRecordCard />

      {!extractedRecord && (
        <div className="chat-input-row">
          <textarea
            rows={2}
            placeholder="Type the interaction details, then press Enter to send…"
            value={draft}
            onChange={(e) => dispatch(updateChatDraft(e.target.value))}
            onKeyDown={handleKeyDown}
          />
          <button className="btn btn--primary" onClick={handleSend} disabled={status === 'sending'}>
            Send
          </button>
        </div>
      )}
    </div>
  );
}