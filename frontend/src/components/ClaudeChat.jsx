import { useState, useEffect, useRef } from 'react'
import { sendChatMessage, getChatHistory } from '../services/api'

export default function ClaudeChat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [includeContext, setIncludeContext] = useState(true)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    loadChatHistory()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const loadChatHistory = async () => {
    try {
      const response = await getChatHistory()
      setMessages(response.data.messages || [])
      setError(null)
    } catch (err) {
      console.error('Failed to load chat history', err)
    }
  }

  const handleSendMessage = async (e) => {
    e.preventDefault()

    if (!input.trim()) return

    const userMessage = { role: 'user', content: input, timestamp: new Date().toISOString() }
    setMessages(prev => [...prev, userMessage])
    setInput('')

    try {
      setLoading(true)
      const response = await sendChatMessage(input, includeContext)

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString(),
        context: response.data.context_used
      }

      setMessages(prev => [...prev, assistantMessage])
      setError(null)
    } catch (err) {
      setError('Failed to send message to Claude')
      setMessages(prev => prev.slice(0, -1))
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>Health AI Assistant</h2>
        <label className="context-toggle">
          <input
            type="checkbox"
            checked={includeContext}
            onChange={(e) => setIncludeContext(e.target.checked)}
          />
          Include Health Context
        </label>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="messages-container">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message message-${msg.role}`}>
            <div className="message-role">{msg.role === 'user' ? 'You' : 'Claude'}</div>
            <div className="message-content">{msg.content}</div>
            {msg.context && (
              <details className="message-context">
                <summary>Health Context Used</summary>
                <pre>{msg.context}</pre>
              </details>
            )}
          </div>
        ))}
        {loading && <div className="message message-assistant loading">Claude is thinking...</div>}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendMessage} className="chat-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask Claude about your health..."
          disabled={loading}
          className="chat-input"
        />
        <button type="submit" disabled={loading || !input.trim()} className="send-btn">
          {loading ? 'Sending...' : 'Send'}
        </button>
      </form>
    </div>
  )
}
