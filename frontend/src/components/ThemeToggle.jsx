// src/components/ThemeToggle.jsx
// -----------------------------------------------------------------------------
import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { toggleDarkMode } from '../redux/interactionSlice';

export default function ThemeToggle() {
  const dispatch = useDispatch();
  const darkMode = useSelector((s) => s.interaction.darkMode);

  return (
    <button
      className="toggle"
      role="switch"
      aria-checked={darkMode}
      aria-label="Toggle dark mode"
      onClick={() => dispatch(toggleDarkMode())}
    >
      <span className="toggle__track">
        <span className="toggle__thumb" />
      </span>
      <span className="toggle__label">{darkMode ? 'Dark' : 'Light'}</span>
    </button>
  );
}