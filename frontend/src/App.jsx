import { useState } from 'react'
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import Dashboard from './components/Dashboard'
import ClaudeChat from './components/ClaudeChat'
import DocumentUpload from './components/DocumentUpload'
import './App.css'

function App() {
  const [user, setUser] = useState(null)

  return (
    <BrowserRouter>
      <div className="app">
        <nav className="navbar">
          <div className="nav-brand">
            <h1>🏃 Health Fitness Tracker</h1>
          </div>
          <ul className="nav-links">
            <li><Link to="/">Dashboard</Link></li>
            <li><Link to="/chat">AI Assistant</Link></li>
            <li><Link to="/documents">Medical Records</Link></li>
          </ul>
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chat" element={<ClaudeChat />} />
            <Route path="/documents" element={<DocumentUpload />} />
          </Routes>
        </main>

        <footer className="footer">
          <p>&copy; 2026 Health Fitness Tracker. Your health, your data.</p>
        </footer>
      </div>
    </BrowserRouter>
  )
}

export default App
