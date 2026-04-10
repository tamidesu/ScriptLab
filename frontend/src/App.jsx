// ============================================================
// src/App.jsx
// Defines all routes explicitly per PROJECT_CONTEXT Section 8.
// Enforces AuthGuard on all private routes.
// ============================================================
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import { AuthProvider } from '@/store/AuthContext'
import { Toaster } from 'react-hot-toast'

// Layouts
import AppShell from '@/components/layout/AppShell'
import AuthGuard from '@/components/layout/AuthGuard'

// Pages
import {
  LoginPage,
  OnboardingPage,
  StudioPage,
  ScreenplayOverviewPage,
  SceneEditorPage,
  CharactersPage,
  CharacterProfilePage,
  DocumentsPage,
  AiChatPage,
  ProfilePage,
  NotFoundPage
} from '@/pages'

function AnimatedRoutes() {
  const location = useLocation()
  
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        {/* PUBLIC ROUTES */}
        <Route path="/auth" element={<LoginPage />} />

        {/* PRIVATE ROUTES */}
        <Route element={<AuthGuard />}>
          <Route path="/onboarding" element={<OnboardingPage />} />
          
          <Route element={<AppShell />}>
            <Route path="/" element={<Navigate to="/studio" replace />} />
            <Route path="/studio" element={<StudioPage />} />
            
            <Route path="/screenplays/:id" element={<ScreenplayOverviewPage />} />
            <Route path="/screenplays/:id/scene/:scene_id" element={<SceneEditorPage />} />
            
            <Route path="/screenplays/:id/characters" element={<CharactersPage />} />
            <Route path="/screenplays/:id/characters/:char_id" element={<CharacterProfilePage />} />
            
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/chat" element={<AiChatPage />} />
            
            <Route path="/profile" element={<ProfilePage />} />
          </Route>
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </AnimatePresence>
  )
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AnimatedRoutes />
        <Toaster 
          position="bottom-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: 'var(--color-surface)',
              color: 'var(--text-primary)',
              border: '1px solid var(--color-surface-border)',
              borderRadius: 'var(--radius-lg)'
            },
            success: { iconTheme: { primary: 'var(--color-success)', secondary: '#fff' } },
            error: { iconTheme: { primary: 'var(--color-danger)', secondary: '#fff' } }
          }} 
        />
      </AuthProvider>
    </BrowserRouter>
  )
}

export default App
