import React, { createContext, useContext, useEffect, useMemo, useState } from "react";

const ThemeContext = createContext(null);
const THEME_KEY = "preppilot_theme_v2";

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState(() => localStorage.getItem(THEME_KEY) || "light");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
  }, [theme]);

  const toggleTheme = () => setTheme((prev) => (prev === "light" ? "dark" : "light"));

  const chartPalette = useMemo(() => {
    if (theme === "dark") {
      return {
        primary: "#00f5ff",
        secondary: "#a855f7",
        success: "#10f5a0",
        warning: "#ffb020",
        axis: "#94a3b8",
        tick: "#cbd5e1",
        grid: "rgba(148, 163, 184, 0.18)",
        tooltip: {
          background: "rgba(15, 22, 44, 0.92)",
          backdropFilter: "blur(12px)",
          border: "1px solid rgba(0, 245, 255, 0.35)",
          borderRadius: 12,
          color: "#f1f5f9",
          boxShadow: "0 12px 28px rgba(2, 6, 23, 0.55)",
        },
      };
    }
    return {
      primary: "#4f46e5",
      secondary: "#9333ea",
      success: "#059669",
      warning: "#d97706",
      axis: "#475569",
      tick: "#334155",
      grid: "rgba(79, 70, 229, 0.11)",
      tooltip: {
        background: "rgba(255, 255, 255, 0.88)",
        backdropFilter: "blur(14px)",
        border: "1px solid rgba(99, 102, 241, 0.28)",
        borderRadius: 12,
        color: "#0f172a",
        boxShadow: "0 12px 28px rgba(79, 70, 229, 0.16)",
      },
    };
  }, [theme]);

  return (
    <ThemeContext.Provider value={{ theme, setTheme, toggleTheme, chartPalette }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}
