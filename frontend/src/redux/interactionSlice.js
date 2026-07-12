// src/redux/interactionSlice.js
// -----------------------------------------------------------------------------
// Single slice covering: theme, mode switch, structured form state, chat state
// (including the agent's proposed record awaiting confirmation), and the
// locally-cached list of saved interactions shown in the "Recently logged"
// panel. Kept as one slice since these all belong to the same screen and
// share the "confirm before saving" flow.
// -----------------------------------------------------------------------------

import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  darkMode: false,
  mode: 'form', // 'form' | 'chat'
  hcps: [
    { id: 'hcp_1', name: 'Dr. Ananya Rao', specialty: 'Cardiology' },
    { id: 'hcp_2', name: 'Dr. Vikram Sen', specialty: 'Endocrinology' },
    { id: 'hcp_3', name: 'Dr. Meera Iyer', specialty: 'Oncology' },
  ],
  form: {
    hcpId: '',
    interactionType: 'Visit',
    date: '',
    productsDiscussed: '',
    samplesProvided: '',
    sentiment: 'Neutral',
    followUpNeeded: false,
    notes: '',
  },
  chat: {
    messages: [], // { role: 'rep' | 'agent', text }
    draft: '',
    extractedRecord: null,
    status: 'idle', // 'idle' | 'sending' | 'error'
  },
  savedInteractions: [],
  toast: null,
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    toggleDarkMode(state) {
      state.darkMode = !state.darkMode;
    },
    setMode(state, action) {
      state.mode = action.payload;
    },
    setHcps(state, action) {
      state.hcps = action.payload;
    },
    updateFormField(state, action) {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm(state) {
      state.form = initialState.form;
    },
    submitFormInteraction(state) {
      state.savedInteractions.unshift({
        id: `int_${Date.now()}`,
        source: 'form',
        ...state.form,
      });
      state.form = initialState.form;
      state.toast = 'Interaction logged.';
    },
    addChatMessage(state, action) {
      state.chat.messages.push(action.payload);
    },
    updateChatDraft(state, action) {
      state.chat.draft = action.payload;
    },
    setChatStatus(state, action) {
      state.chat.status = action.payload;
    },
    setExtractedRecord(state, action) {
      state.chat.extractedRecord = action.payload;
    },
    updateExtractedField(state, action) {
      const { field, value } = action.payload;
      if (state.chat.extractedRecord) {
        state.chat.extractedRecord[field] = value;
      }
    },
    confirmExtractedRecord(state) {
      if (state.chat.extractedRecord) {
        state.savedInteractions.unshift({
          id: `int_${Date.now()}`,
          source: 'chat',
          ...state.chat.extractedRecord,
        });
        state.chat.extractedRecord = null;
        state.chat.messages = [];
        state.toast = 'Interaction logged from chat.';
      }
    },
    discardExtractedRecord(state) {
      state.chat.extractedRecord = null;
    },
    dismissToast(state) {
      state.toast = null;
    },
  },
});

export const {
  toggleDarkMode,
  setMode,
  setHcps,
  updateFormField,
  resetForm,
  submitFormInteraction,
  addChatMessage,
  updateChatDraft,
  setChatStatus,
  setExtractedRecord,
  updateExtractedField,
  confirmExtractedRecord,
  discardExtractedRecord,
  dismissToast,
} = interactionSlice.actions;

export default interactionSlice.reducer;