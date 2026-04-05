import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useState } from 'react'
import MainLayout from './components/layout/MainLayout'
import HomePage from './pages/HomePage'
import AnalysisPage from './pages/AnalysisPage'
import ReviewPage from './pages/ReviewPage'

export default function App() {
  const [sessionKey, setSessionKey] = useState(0)

  const handleNewSession = () => {
    setSessionKey(prev => prev + 1)
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route element={<MainLayout onNewSession={handleNewSession} key={sessionKey} />}>
          <Route path="/analysis" element={<AnalysisPage key={sessionKey} />} />
          <Route path="/review" element={<ReviewPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  )
}
