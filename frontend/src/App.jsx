
import { useEffect, useState } from 'react'
import './App.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const WS = API.replace(/^http/, 'ws')
function App() {
  const [matches, setMatches] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [innings, setInnings] = useState(1)
  const [balls, setBalls] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [wsConnected, setWsConnected] = useState(false)

  const [token, setToken] = useState(
    () => localStorage.getItem('krikbuzz_token') || ''
  )
  const [user, setUser] = useState(null)
  const [authLoading, setAuthLoading] = useState(true)
  const [authMode, setAuthMode] = useState('login')
  const [authError, setAuthError] = useState('')
  const [authMessage, setAuthMessage] = useState('')
  const [authSubmitting, setAuthSubmitting] = useState(false)

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  // M4: Predictions and leaderboard
  const [predictionInnings, setPredictionInnings] = useState(1)
  const [predictionOver, setPredictionOver] = useState('1')
  const [predictionBucket, setPredictionBucket] = useState('6-10')
  const [predictionStatus, setPredictionStatus] = useState('')
  const [predictionError, setPredictionError] = useState('')
  const [predictionLoading, setPredictionLoading] = useState(false)
  const [leaderboard, setLeaderboard] = useState([])
  const [leaderboardLoading, setLeaderboardLoading] = useState(false)

  // M5: Fan chat
  const [chatMessages, setChatMessages] = useState([])
  const [chatText, setChatText] = useState('')
  const [chatLoading, setChatLoading] = useState(false)
  const [chatSubmitting, setChatSubmitting] = useState(false)
  const [chatError, setChatError] = useState('')
  const [chatStatus, setChatStatus] = useState('')

  // M6: Ask the Match
  const [askQuestion, setAskQuestion] = useState('')
  const [askAnswer, setAskAnswer] = useState(null)
  const [askLoading, setAskLoading] = useState(false)
  const [askError, setAskError] = useState('')

  const selectedMatch = matches.find(
    match => match.id === selectedId
  )

  const scoreboard =
    (innings === 1
      ? selectedMatch?.scoreboard
      : selectedMatch?.innings2_scoreboard) || {
      runs: 0,
      wickets: 0,
      overs: '0.0',
      run_rate: 0
    }

  function authHeaders() {
    return {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  }

  async function readResponse(response) {
    const data = await response.json().catch(() => ({}))

    if (!response.ok) {
      throw new Error(
        data.detail || data.message || 'Request failed. Please try again.'
      )
    }

    return data
  }

  // Restore login session
  useEffect(() => {
    async function restoreSession() {
      if (!token) {
        setAuthLoading(false)
        return
      }

      try {
        const response = await fetch(`${API}/api/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        })

        if (!response.ok) {
          throw new Error('Session expired')
        }

        const data = await response.json()
        setUser(data)
      } catch {
        localStorage.removeItem('krikbuzz_token')
        setToken('')
        setUser(null)
      } finally {
        setAuthLoading(false)
      }
    }

    restoreSession()
  }, [token])

  // Login and signup
  async function handleAuth(event) {
    event.preventDefault()
    setAuthError('')
    setAuthMessage('')

    if (authMode === 'signup' && name.trim().length < 2) {
      setAuthError('Name must contain at least 2 characters.')
      return
    }

    if (!email.trim() || password.length < 8) {
      setAuthError('Enter a valid email and password of at least 8 characters.')
      return
    }

    setAuthSubmitting(true)

    try {
      const endpoint = authMode === 'signup' ? 'signup' : 'login'

      const body =
        authMode === 'signup'
          ? {
              name: name.trim(),
              email: email.trim(),
              password
            }
          : {
              email: email.trim(),
              password
            }

      const response = await fetch(`${API}/api/auth/${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(body)
      })

      const data = await readResponse(response)

      localStorage.setItem('krikbuzz_token', data.token)
      setToken(data.token)
      setUser(data.user)
      setPassword('')
      setName('')
      setAuthError('')
      setAuthMessage('')
    } catch (err) {
      setAuthError(err.message)
    } finally {
      setAuthSubmitting(false)
    }
  }

  function logout() {
    localStorage.removeItem('krikbuzz_token')
    setToken('')
    setUser(null)
    setAuthMode('login')
    setPassword('')
    setChatMessages([])
    setLeaderboard([])
    setAskAnswer(null)
    setAuthMessage('You have been logged out.')
  }

  // Load matches
  async function loadMatches() {
    try {
      const response = await fetch(`${API}/api/matches`)

      if (!response.ok) {
        throw new Error('Unable to load matches')
      }

      const data = await response.json()
      setMatches(data)

      setSelectedId(previous => {
        if (previous && data.some(match => match.id === previous)) {
          return previous
        }

        return data.length ? data[0].id : null
      })

      setError('')
    } catch {
      setError('Cannot connect to backend. Please check the server.')
    } finally {
      setLoading(false)
    }
  }

  // Load ball history
  async function loadBalls(matchId) {
    if (!matchId) return

    try {
      const response = await fetch(
        `${API}/api/matches/${matchId}/balls?since=0`
      )

      if (!response.ok) return

      const data = await response.json()
      setBalls(data.slice(-12).reverse())
    } catch {
      console.error('Unable to load ball history.')
    }
  }

  useEffect(() => {
    loadMatches()
    const interval = setInterval(loadMatches, 3000)

    return () => clearInterval(interval)
  }, [])

  // WebSocket: live balls, AI commentary and chat
  useEffect(() => {
    if (!selectedId) {
      setBalls([])
      setWsConnected(false)
      return
    }

    let socket
    let cancelled = false
    let retryTimer

    async function connectWebSocket() {
      setBalls([])
      await loadBalls(selectedId)

      if (cancelled) return

      socket = new WebSocket(
        `${WS}/ws?matchId=${selectedId}&since=0`
      )

      socket.onopen = () => {
        setWsConnected(true)
      }

      socket.onclose = () => {
        setWsConnected(false)

        if (!cancelled) {
          retryTimer = setTimeout(connectWebSocket, 2000)
        }
      }

      socket.onerror = () => {
        setWsConnected(false)
      }

      socket.onmessage = event => {
        try {
          const message = JSON.parse(event.data)

          if (message.type === 'ball_update') {
            const newBall = message.data

            setBalls(previous => {
              const updated = [
                newBall,
                ...previous.filter(
                  ball =>
                    ball.sequence_number !== newBall.sequence_number
                )
              ]

              return updated.slice(0, 12)
            })

            loadMatches()
          }

          if (message.type === 'commentary_update') {
            const update = message.data

            setBalls(previous =>
              previous.map(ball =>
                ball.sequence_number === update.sequence_number
                  ? {
                      ...ball,
                      commentary: update.commentary
                    }
                  : ball
              )
            )
          }

          if (message.type === 'chat_message') {
            const incoming = message.data

            setChatMessages(previous => {
              if (previous.some(item => item.id === incoming.id)) {
                return previous
              }

              return [...previous, incoming]
            })
          }
        } catch (err) {
          console.error('WebSocket message error:', err)
        }
      }
    }

    connectWebSocket()

    return () => {
      cancelled = true
      clearTimeout(retryTimer)

      if (socket) {
        socket.close()
      }

      setWsConnected(false)
    }
  }, [selectedId])

  // M4 and M5: Load leaderboard and chat history
  useEffect(() => {
    if (!selectedId || !user || !token) {
      setChatMessages([])
      setLeaderboard([])
      return
    }

    let cancelled = false

    async function loadFeatureData() {
      setLeaderboardLoading(true)
      setChatLoading(true)
      setChatError('')

      try {
        const [leaderboardResponse, chatResponse] = await Promise.all([
          fetch(`${API}/api/matches/${selectedId}/leaderboard`, {
            headers: authHeaders()
          }),
          fetch(`${API}/api/matches/${selectedId}/chat`, {
            headers: authHeaders()
          })
        ])

        if (!leaderboardResponse.ok) {
          throw new Error('Unable to load leaderboard.')
        }

        if (!chatResponse.ok) {
          throw new Error('Unable to load chat history.')
        }

        const [leaderboardData, chatData] = await Promise.all([
          leaderboardResponse.json(),
          chatResponse.json()
        ])

        if (!cancelled) {
          setLeaderboard(leaderboardData)
          setChatMessages(chatData)
        }
      } catch (err) {
        if (!cancelled) {
          setChatError(err.message)
        }
      } finally {
        if (!cancelled) {
          setLeaderboardLoading(false)
          setChatLoading(false)
        }
      }
    }

    loadFeatureData()

    return () => {
      cancelled = true
    }
  }, [selectedId, user, token])

  // M4: Submit prediction
  async function submitPrediction(event) {
    event.preventDefault()
    setPredictionError('')
    setPredictionStatus('')

    if (!selectedId) {
      setPredictionError('Please select a match first.')
      return
    }

    const over = Number(predictionOver)

    if (!Number.isInteger(over) || over < 1) {
      setPredictionError('Enter a valid over number.')
      return
    }

    setPredictionLoading(true)

    try {
      const response = await fetch(
        `${API}/api/matches/${selectedId}/predictions`,
        {
          method: 'POST',
          headers: authHeaders(),
          body: JSON.stringify({
            innings: Number(predictionInnings),
            over_number: over,
            predicted_bucket: predictionBucket
          })
        }
      )

      const data = await readResponse(response)

      setPredictionStatus(
        data.message || 'Prediction submitted successfully!'
      )
    } catch (err) {
      setPredictionError(err.message)
    } finally {
      setPredictionLoading(false)
    }
  }

  // M4: Refresh leaderboard
  async function refreshLeaderboard() {
    if (!selectedId) return

    setLeaderboardLoading(true)

    try {
      const response = await fetch(
        `${API}/api/matches/${selectedId}/leaderboard`,
        {
          headers: authHeaders()
        }
      )

      const data = await readResponse(response)
      setLeaderboard(data)
    } catch (err) {
      setPredictionError(err.message)
    } finally {
      setLeaderboardLoading(false)
    }
  }

  // M5: Send chat message
  async function sendChatMessage(event) {
    event.preventDefault()
    setChatError('')
    setChatStatus('')

    const message = chatText.trim()

    if (!message) {
      setChatError('Please enter a message.')
      return
    }

    if (message.length > 500) {
      setChatError('Message cannot exceed 500 characters.')
      return
    }

    setChatSubmitting(true)

    try {
      const response = await fetch(
        `${API}/api/matches/${selectedId}/chat`,
        {
          method: 'POST',
          headers: authHeaders(),
          body: JSON.stringify({ message })
        }
      )

      const data = await readResponse(response)

      if (data.chat) {
        setChatMessages(previous => {
          if (previous.some(item => item.id === data.chat.id)) {
            return previous
          }

          return [...previous, data.chat]
        })
      }

      setChatText('')
      setChatStatus('Message sent successfully.')
    } catch (err) {
      setChatError(err.message)
    } finally {
      setChatSubmitting(false)
    }
  }

  // M6: Ask the Match
  async function askTheMatch(event) {
    event.preventDefault()
    setAskError('')
    setAskAnswer(null)

    const question = askQuestion.trim()

    if (question.length < 3 || question.length > 500) {
      setAskError('Question must contain between 3 and 500 characters.')
      return
    }

    setAskLoading(true)

    try {
      const response = await fetch(
        `${API}/api/matches/${selectedId}/ask`,
        {
          method: 'POST',
          headers: authHeaders(),
          body: JSON.stringify({ question })
        }
      )

      const data = await readResponse(response)
      setAskAnswer(data)
    } catch (err) {
      setAskError(err.message)
    } finally {
      setAskLoading(false)
    }
  }

  function getAnswerText(answer) {
    if (typeof answer === 'string') return answer

    if (!answer) return ''

    return (
      answer.answer ||
      answer.response ||
      answer.message ||
      answer.commentary ||
      JSON.stringify(answer, null, 2)
    )
  }

  if (authLoading) {
    return (
      <div className="app">
        <div className="state-message" role="status">
          Checking your login session...
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="brand-icon">🏏</span>
          <div>
            <h1>KRIKBUZZ <span>LIVE</span></h1>
            <p>REAL-TIME CRICKET EXPERIENCE</p>
          </div>
        </div>

        <div className="connection">
          <span className={`connection-dot ${wsConnected ? 'online' : ''}`} />
          {wsConnected ? 'WebSocket connected' : 'Connecting to live feed...'}
        </div>

        {user && (
          <div className="user-menu">
            <span>{user.name} · {user.role}</span>
            <button type="button" onClick={logout}>
              Logout
            </button>
          </div>
        )}
      </header>

      <main className="container">
        {!user ? (
          <section className="auth-section">
            <div className="auth-card">
              <div className="auth-icon">🏏</div>
              <p className="eyebrow">WELCOME TO KRIKBUZZ LIVE</p>

              <h2>
                {authMode === 'login'
                  ? 'Welcome Back!'
                  : 'Create Your Account'}
              </h2>

              <p className="auth-description">
                {authMode === 'login'
                  ? 'Login to enjoy your complete cricket experience.'
                  : 'Join the cricket community and enjoy live match features.'}
              </p>

              <div className="auth-tabs">
                <button
                  type="button"
                  className={authMode === 'login' ? 'active' : ''}
                  onClick={() => {
                    setAuthMode('login')
                    setAuthError('')
                    setAuthMessage('')
                  }}
                >
                  Login
                </button>

                <button
                  type="button"
                  className={authMode === 'signup' ? 'active' : ''}
                  onClick={() => {
                    setAuthMode('signup')
                    setAuthError('')
                    setAuthMessage('')
                  }}
                >
                  Sign Up
                </button>
              </div>

              <form onSubmit={handleAuth}>
                {authMode === 'signup' && (
                  <div className="form-group">
                    <label htmlFor="auth-name">Full Name</label>
                    <input
                      id="auth-name"
                      type="text"
                      value={name}
                      onChange={event => setName(event.target.value)}
                      placeholder="Enter your name"
                      minLength={2}
                      maxLength={100}
                      autoComplete="name"
                      required
                    />
                  </div>
                )}

                <div className="form-group">
                  <label htmlFor="auth-email">Email Address</label>
                  <input
                    id="auth-email"
                    type="email"
                    value={email}
                    onChange={event => setEmail(event.target.value)}
                    placeholder="Enter your email"
                    autoComplete="email"
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="auth-password">Password</label>
                  <input
                    id="auth-password"
                    type="password"
                    value={password}
                    onChange={event => setPassword(event.target.value)}
                    placeholder="Minimum 8 characters"
                    minLength={8}
                    maxLength={128}
                    autoComplete={
                      authMode === 'login'
                        ? 'current-password'
                        : 'new-password'
                    }
                    required
                  />
                </div>

                {authError && (
                  <div className="auth-error" role="alert">
                    {authError}
                  </div>
                )}

                {authMessage && (
                  <div className="auth-success" role="status">
                    {authMessage}
                  </div>
                )}

                <button
                  className="auth-submit"
                  type="submit"
                  disabled={authSubmitting}
                >
                  {authSubmitting
                    ? 'Please wait...'
                    : authMode === 'login'
                      ? 'Login to Krikbuzz'
                      : 'Create Account'}
                </button>
              </form>

              <p className="auth-note">
                New accounts are registered with the Fan role.
              </p>
            </div>
          </section>
        ) : (
          <>
            <section className="welcome">
              <div>
                <p className="eyebrow">YOUR CRICKET. YOUR MOMENT.</p>
                <h2>Live Cricket Centre</h2>
                <p className="welcome-text">
                  Follow every delivery, track the scoreboard and experience
                  AI-powered cricket commentary.
                </p>
              </div>
              <div className="welcome-icon">🏆</div>
            </section>

            {error && (
              <div className="error-message" role="alert">
                {error}
              </div>
            )}

            <section className="section">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">MATCH CENTRE</p>
                  <h2>Available Matches</h2>
                </div>
                <span className="match-count">
                  {matches.length} MATCHES
                </span>
              </div>

              {loading ? (
                <div className="state-message" role="status">
                  Loading matches...
                </div>
              ) : matches.length === 0 ? (
                <div className="state-message">
                  No matches available right now.
                </div>
              ) : (
                <div className="match-grid">
                  {matches.map(match => (
                    <button
                      type="button"
                      key={match.id}
                      className={`match-card ${
                        selectedId === match.id ? 'selected' : ''
                      }`}
                      onClick={() => {
                        setSelectedId(match.id)
                        setInnings(1)
                        setPredictionInnings(1)
                        setPredictionStatus('')
                        setPredictionError('')
                        setAskAnswer(null)
                      }}
                      aria-pressed={selectedId === match.id}
                    >
                      <div className="match-card-top">
                        <span className="match-label">
                          MATCH #{match.id}
                        </span>
                        <span className={`status ${match.status}`}>
                          {match.status?.toUpperCase() || 'UNKNOWN'}
                        </span>
                      </div>

                      <div className="teams">
                        <strong>{match.team1}</strong>
                        <span>VS</span>
                        <strong>{match.team2}</strong>
                      </div>

                      <p className="match-select">
                        {selectedId === match.id
                          ? 'Currently selected'
                          : 'View match →'}
                      </p>
                    </button>
                  ))}
                </div>
              )}
            </section>

            {selectedMatch && (
              <>
                <section className="section">
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">LIVE SCOREBOARD</p>
                      <h2>
                        {selectedMatch.team1} vs {selectedMatch.team2}
                      </h2>
                    </div>
                    <span className="live-tag">● LIVE CENTRE</span>
                  </div>

                  <div className="score-card">
                    <div className="innings-tabs">
                      <button
                        type="button"
                        className={innings === 1 ? 'active' : ''}
                        onClick={() => setInnings(1)}
                      >
                        1st Innings
                      </button>

                      <button
                        type="button"
                        className={innings === 2 ? 'active' : ''}
                        onClick={() => setInnings(2)}
                      >
                        2nd Innings
                      </button>
                    </div>

                    <div className="score-content">
                      <p className="score-team">
                        {innings === 1
                          ? selectedMatch.team1
                          : selectedMatch.team2}
                      </p>

                      <div className="main-score">
                        {scoreboard.runs}
                        <span> / {scoreboard.wickets}</span>
                      </div>

                      <p className="overs">Overs: {scoreboard.overs}</p>

                      <div className="score-stats">
                        <div>
                          <span>RUN RATE</span>
                          <strong>{scoreboard.run_rate}</strong>
                        </div>
                        <div>
                          <span>WICKETS</span>
                          <strong>{scoreboard.wickets}</strong>
                        </div>
                        <div>
                          <span>OVERS</span>
                          <strong>{scoreboard.overs}</strong>
                        </div>
                      </div>
                    </div>
                  </div>
                </section>

                <section className="section">
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">DELIVERY TRACKER</p>
                      <h2>Ball-by-Ball Updates</h2>
                    </div>
                    <span className="match-count">LATEST 12 BALLS</span>
                  </div>

                  {balls.length === 0 ? (
                    <div className="state-message">
                      No ball updates available yet.
                    </div>
                  ) : (
                    <div className="balls-list">
                      {balls.map(ball => (
                        <article
                          className="ball-card"
                          key={ball.sequence_number}
                        >
                          <div className="ball-number">
                            #{ball.sequence_number}
                          </div>

                          <div className="ball-details">
                            <div className="ball-top">
                              <strong>{ball.batter || 'Batter'}</strong>
                              <span>
                                {ball.total_runs ?? ball.runs} RUNS
                                {ball.is_wicket ? ' • WICKET' : ''}
                              </span>
                            </div>

                            <span className="bowler">
                              vs {ball.bowler || 'Bowler'}
                            </span>

                            <span className="ball-commentary">
                              {ball.commentary ||
                                'AI commentary loading...'}
                            </span>
                          </div>
                        </article>
                      ))}
                    </div>
                  )}
                </section>

                {/* M4: Predictions */}
                <section className="section feature-section">
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">M4 · FAN CHALLENGE</p>
                      <h2>Over Predictions</h2>
                    </div>
                    <span className="feature-icon">🎯</span>
                  </div>

                  <p className="feature-description">
                    Predict the total runs in an upcoming over and earn
                    points when your prediction matches the result.
                  </p>

                  <form className="feature-form" onSubmit={submitPrediction}>
                    <div className="form-group">
                      <label htmlFor="prediction-innings">Select Innings</label>
                      <select
                        id="prediction-innings"
                        value={predictionInnings}
                        onChange={event =>
                          setPredictionInnings(Number(event.target.value))
                        }
                      >
                        <option value={1}>1st Innings</option>
                        <option value={2}>2nd Innings</option>
                      </select>
                    </div>

                    <div className="form-group">
                      <label htmlFor="prediction-over">Over Number</label>
                      <input
                        id="prediction-over"
                        type="number"
                        min="1"
                        max={selectedMatch.overs_limit || 50}
                        value={predictionOver}
                        onChange={event => setPredictionOver(event.target.value)}
                        required
                      />
                    </div>

                    <div className="form-group">
                      <label htmlFor="prediction-bucket">
                        Predicted Runs
                      </label>
                      <select
                        id="prediction-bucket"
                        value={predictionBucket}
                        onChange={event => setPredictionBucket(event.target.value)}
                      >
                        <option value="0-5">0–5 Runs</option>
                        <option value="6-10">6–10 Runs</option>
                        <option value="11+">11+ Runs</option>
                      </select>
                    </div>

                    {predictionError && (
                      <div className="auth-error" role="alert">
                        {predictionError}
                      </div>
                    )}

                    {predictionStatus && (
                      <div className="auth-success" role="status">
                        {predictionStatus}
                      </div>
                    )}

                    <button
                      className="feature-button"
                      type="submit"
                      disabled={predictionLoading}
                    >
                      {predictionLoading
                        ? 'Submitting...'
                        : 'Submit Prediction'}
                    </button>
                  </form>

                  <div className="leaderboard-heading">
                    <div>
                      <p className="eyebrow">TOP FANS</p>
                      <h3>Prediction Leaderboard</h3>
                    </div>

                    <button
                      type="button"
                      className="refresh-button"
                      onClick={refreshLeaderboard}
                      disabled={leaderboardLoading}
                    >
                      {leaderboardLoading ? 'Loading...' : '↻ Refresh'}
                    </button>
                  </div>

                  {leaderboardLoading ? (
                    <div className="state-message">
                      Loading leaderboard...
                    </div>
                  ) : leaderboard.length === 0 ? (
                    <div className="state-message">
                      No leaderboard points yet. Be the first to predict!
                    </div>
                  ) : (
                    <div className="leaderboard-list">
                      {leaderboard.map((item, index) => (
                        <div className="leaderboard-row" key={item.user_id}>
                          <span className="leaderboard-rank">
                            {index + 1}
                          </span>
                          <strong>{item.name}</strong>
                          <span className="leaderboard-points">
                            {item.points} points
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </section>

                {/* M5: Fan Chat */}
                <section className="section feature-section">
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">M5 · CRICKET COMMUNITY</p>
                      <h2>Fan Chat</h2>
                    </div>
                    <span className="feature-icon">💬</span>
                  </div>

                  <p className="feature-description">
                    Share your match reactions with other fans. Messages
                    are moderated and limited to keep the conversation safe.
                  </p>

                  <div className="chat-panel">
                    <div className="chat-messages" aria-live="polite">
                      {chatLoading ? (
                        <div className="state-message">
                          Loading chat messages...
                        </div>
                      ) : chatMessages.length === 0 ? (
                        <div className="state-message">
                          No messages yet. Start the conversation!
                        </div>
                      ) : (
                        chatMessages.map(message => (
                          <article
                            className={`chat-message ${
                              message.user_id === user.id ? 'own-message' : ''
                            }`}
                            key={message.id}
                          >
                            <div className="chat-message-top">
                              <strong>
                                {message.user_id === user.id
                                  ? 'You'
                                  : `Fan #${message.user_id}`}
                              </strong>
                              <span>
                                {message.created_at
                                  ? new Date(message.created_at).toLocaleTimeString(
                                      [],
                                      { hour: '2-digit', minute: '2-digit' }
                                    )
                                  : ''}
                              </span>
                            </div>
                            <p>{message.message}</p>
                          </article>
                        ))
                      )}
                    </div>

                    <form className="chat-form" onSubmit={sendChatMessage}>
                      <label htmlFor="chat-text">Your message</label>
                      <textarea
                        id="chat-text"
                        value={chatText}
                        onChange={event => setChatText(event.target.value)}
                        placeholder="Share your cricket thoughts..."
                        maxLength={500}
                        rows={3}
                      />

                      <div className="chat-form-bottom">
                        <span>{chatText.length}/500</span>
                        <button
                          type="submit"
                          className="feature-button"
                          disabled={chatSubmitting || !chatText.trim()}
                        >
                          {chatSubmitting ? 'Sending...' : 'Send Message'}
                        </button>
                      </div>
                    </form>
                  </div>

                  {chatError && (
                    <div className="auth-error" role="alert">
                      {chatError}
                    </div>
                  )}

                  {chatStatus && (
                    <div className="auth-success" role="status">
                      {chatStatus}
                    </div>
                  )}
                </section>

                {/* M6: Ask the Match */}
                <section className="section feature-section">
                  <div className="section-heading">
                    <div>
                      <p className="eyebrow">M6 · AI MATCH INTELLIGENCE</p>
                      <h2>Ask the Match</h2>
                    </div>
                    <span className="feature-icon">🤖</span>
                  </div>

                  <p className="feature-description">
                    Ask questions about this match. The AI assistant uses
                    available stored match information to answer.
                  </p>

                  <form className="feature-form" onSubmit={askTheMatch}>
                    <div className="form-group">
                      <label htmlFor="ask-question">
                        What would you like to know?
                      </label>
                      <textarea
                        id="ask-question"
                        value={askQuestion}
                        onChange={event => setAskQuestion(event.target.value)}
                        placeholder="Example: What is the current score?"
                        minLength={3}
                        maxLength={500}
                        rows={4}
                        required
                      />
                      <span className="input-counter">
                        {askQuestion.length}/500
                      </span>
                    </div>

                    {askError && (
                      <div className="auth-error" role="alert">
                        {askError}
                      </div>
                    )}

                    <button
                      type="submit"
                      className="feature-button"
                      disabled={askLoading || askQuestion.trim().length < 3}
                    >
                      {askLoading ? 'AI is thinking...' : 'Ask AI Assistant'}
                    </button>
                  </form>

                  {askAnswer && (
                    <div className="ai-answer" role="status">
                      <div className="ai-answer-heading">
                        <span>🤖</span>
                        <strong>AI Match Assistant</strong>
                      </div>

                      <p>{getAnswerText(askAnswer)}</p>

                      {askAnswer.source && (
                        <span className="answer-source">
                          Source: {askAnswer.source}
                        </span>
                      )}

                      {askAnswer.method && (
                        <span className="answer-method">
                          Method: {askAnswer.method}
                        </span>
                      )}
                    </div>
                  )}
                </section>
              </>
            )}
          </>
        )}
      </main>

      <footer className="footer">
        <p>KRIKBUZZ LIVE © 2026</p>
        <p>Powered by Real-Time Data & AI Commentary</p>
      </footer>
    </div>
  )
}

export default App
