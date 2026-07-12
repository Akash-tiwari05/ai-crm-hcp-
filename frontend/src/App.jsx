// src/App.jsx
// -----------------------------------------------------------------------------
// Root component. Composes the Redux Provider, top bar (title + dark mode
// toggle), the form/chat mode switch, and the recently-logged list. The
// actual mode components live in features/form and features/chat.
// -----------------------------------------------------------------------------

import React, { useEffect } from 'react';
import { Provider, useDispatch, useSelector } from 'react-redux';
import { store } from './redux/store';
import { setMode, dismissToast } from './redux/interactionSlice';
import ThemeToggle from './components/ThemeToggle';
import StructuredForm from './features/form/StructuredForm';
import ChatPanel from './features/chat/ChatPanel';
import './styles/theme.css';

function ModeSwitch() {
  const dispatch = useDispatch();
  const mode = useSelector((s) => s.interaction.mode);

  return (
    <div className="mode-switch" role="tablist" aria-label="Logging mode">
      <button
        role="tab"
        aria-selected={mode === 'form'}
        className={`mode-switch__tab ${mode === 'form' ? 'is-active' : ''}`}
        onClick={() => dispatch(setMode('form'))}
      >
        Structured Form
      </button>
      <button
        role="tab"
        aria-selected={mode === 'chat'}
        className={`mode-switch__tab ${mode === 'chat' ? 'is-active' : ''}`}
        onClick={() => dispatch(setMode('chat'))}
      >
        Conversational
      </button>
    </div>
  );
}

function RecentInteractions() {
  const saved = useSelector((s) => s.interaction.savedInteractions);
  if (saved.length === 0) return null;

  return (
    <section className="recent">
      <h2>Recently logged</h2>
      <ul>
        {saved.slice(0, 5).map((rec) => (
          <li key={rec.id} className="recent__item">
            <span className="recent__badge">{rec.source === 'chat' ? 'Chat' : 'Form'}</span>
            <span>{rec.hcpName || rec.hcpId || 'Unspecified HCP'}</span>
            <span className="recent__type">{rec.interactionType}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Toast() {
  const dispatch = useDispatch();
  const toast = useSelector((s) => s.interaction.toast);

  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => dispatch(dismissToast()), 2500);
    return () => clearTimeout(t);
  }, [toast, dispatch]);

  if (!toast) return null;
  return <div className="toast">{toast}</div>;
}

function Screen() {
  const darkMode = useSelector((s) => s.interaction.darkMode);
  const mode = useSelector((s) => s.interaction.mode);

  return (
    <div className="app-root" data-theme={darkMode ? 'dark' : 'light'}>
      <div className="app-shell">
        <header className="topbar">
          <div className="topbar__title">
            <span className="topbar__eyebrow">HCP Module</span>
            <h1>Log Interaction</h1>
          </div>
          <ThemeToggle />
        </header>

        <ModeSwitch />
        {mode === 'form' ? <StructuredForm /> : <ChatPanel />}
        <RecentInteractions />
      </div>
      <Toast />
    </div>
  );
}

export default function App() {
  return (
    <Provider store={store}>
      <Screen />
    </Provider>
  );
}