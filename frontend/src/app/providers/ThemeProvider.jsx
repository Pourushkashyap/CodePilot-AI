import React, { useCallback, useEffect, useMemo, useState } from "react";
import { ThemeContext } from "./themeContext.js";

const STORAGE_KEY = "cp_theme_mode";
const MODES = ["dark", "light"];

function resolve(mode) {
  return mode === "light" ? "light" : "dark";
}

function initialMode() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (MODES.includes(saved)) return saved;
    // Migrate the removed "system" preference to the dark default.
    if (saved === "system") localStorage.setItem(STORAGE_KEY, "dark");
    return "dark"; // Dark is the default.
  } catch {
    return "dark";
  }
}

export function ThemeProvider({ children }) {
  const [mode, setModeState] = useState(initialMode);
  const [resolvedTheme, setResolvedTheme] = useState(() => resolve(initialMode()));

  useEffect(() => {
    const next = resolve(mode);
    setResolvedTheme(next);
    document.documentElement.dataset.theme = next;
    document.documentElement.style.colorScheme = next;
  }, [mode]);

  const setMode = useCallback((next) => {
    if (!MODES.includes(next)) return;
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      /* storage unavailable */
    }
    setModeState(next);
  }, []);

  const value = useMemo(
    () => ({ mode, resolvedTheme, setMode }),
    [mode, resolvedTheme, setMode]
  );

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}
