// src/main.jsx
// -----------------------------------------------------------------------------
// Vite entry point. If your project uses Create React App instead, this is
// the equivalent of index.js — rename accordingly and point react-dom's
// createRoot at document.getElementById('root') the same way.
// -----------------------------------------------------------------------------

import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);