# Krikbuzz Live – System Architecture

## 1. Project Overview

Krikbuzz Live is a full-stack cricket application designed to provide
match information, ball-by-ball updates, fan predictions, leaderboards,
live chat, and AI-powered cricket commentary.

## 2. Technology Stack

### Frontend
- React.js
- JavaScript
- CSS
- Vite

### Backend
- Python
- FastAPI
- SQLAlchemy
- REST API
- WebSocket communication

### Database and Security
- SQLite
- JWT authentication
- Password hashing
- Role-based access control

### AI Integration
- Google Gemini API for AI-powered cricket commentary.

### Deployment
- Frontend: Vercel
- Backend: Render
- Source code: GitHub

## 3. System Architecture Diagram

```mermaid
flowchart TD
    A[User / Fan / Admin] --> B[React Frontend]
    B --> C[FastAPI Backend]
    B <-->|WebSocket| C
    C --> D[Authentication and Authorization]
    C --> E[Match and Ball Services]
    C --> F[Prediction and Leaderboard Services]
    C --> G[Live Chat Services]
    C --> H[AI Commentary Service]
    D --> I[(SQLite Database)]
    E --> I
    F --> I
    G --> I
    H --> J[Google Gemini API]
    H --> I