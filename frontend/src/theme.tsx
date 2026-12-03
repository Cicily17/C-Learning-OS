import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { Theme } from '@astryxdesign/core/theme'
import { themes } from './astryx-themes'

export type ThemeMode = 'dark' | 'light'
const KEY = 'clo_theme'

type ThemeCtx = {
  mode: ThemeMode
  isDark: boolean
  setMode: (m: ThemeMode) => void
  toggle: () => void
}

const Ctx = createContext<ThemeCtx>({
  mode: 'dark', isDark: true, setMode: () => {}, toggle: () => {},
})

export function useAppTheme() {
  return useContext(Ctx)
}

export function AppThemeProvider({ children }: { children: ReactNode }) {
  const [mode, setMode] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem(KEY)
    return saved === 'light' || saved === 'dark' ? saved : 'dark'
  })

  useEffect(() => {
    document.documentElement.dataset.mode = mode
    document.documentElement.style.colorScheme = mode
    localStorage.setItem(KEY, mode)
  }, [mode])

  const value = useMemo<ThemeCtx>(() => ({
    mode,
    isDark: mode === 'dark',
    setMode,
    toggle: () => setMode(mode === 'dark' ? 'light' : 'dark'),
  }), [mode])

  return (
    <Ctx.Provider value={value}>
      <Theme theme={themes['c-cyber']} mode={mode}>{children}</Theme>
    </Ctx.Provider>
  )
}
