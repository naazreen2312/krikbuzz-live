\# 🏏 Krikbuzz Live

\### Real-Time Cricket Match Centre Powered by AI



\*\*Krikbuzz Live\*\* is a real-time cricket match platform designed to bring fans closer to the game through live ball-by-ball updates, interactive predictions, fan discussions and AI-powered cricket insights.



The platform combines a React frontend with a FastAPI backend to deliver an interactive cricket experience.



\---



\## 🚀 Key Features



\### M1 – Authentication \& Role Management

\- User registration and login.

\- Secure password hashing.

\- JWT-based authentication.

\- Fan and Admin roles.

\- Role-based access control.



\### M2 – Live Cricket Data \& Scoreboard

\- Ball-by-ball match data storage.

\- Unique and increasing sequence numbers.

\- Accurate runs, wickets and overs calculation.

\- Run-rate calculation.

\- Support for both innings.



\### M3 – Real-Time Match Updates

\- WebSocket-based live communication.

\- Real-time ball delivery.

\- Missed-ball replay after reconnection.

\- Sequence-based event ordering.

\- AI commentary updates.



\### M4 – Fan Predictions \& Leaderboard

\- Predict runs in upcoming overs.

\- Prediction categories:

&#x20; - 0–5 Runs

&#x20; - 6–10 Runs

&#x20; - 11+ Runs

\- Prediction locking when an over starts.

\- Points awarded based on prediction accuracy.

\- Fan leaderboard.



\### M5 – Fan Chat \& Community

\- Match-based fan discussions.

\- Real-time chat updates.

\- AI-assisted message moderation.

\- Message rate limiting.

\- Chat history.



\### M6 – AI Match Intelligence

\- AI-generated ball-by-ball commentary.

\- Ask the Match question-answering assistant.

\- Match-data-based responses.

\- Fallback responses when AI services are unavailable.



\### M7 – Product Quality \& User Experience

\- Responsive React dashboard.

\- Interactive match interface.

\- Loading and error handling.

\- Accessible interface improvements.

\- Mobile-friendly styling.



\---



\## 🛠️ Technology Stack



| Category | Technologies |

|---|---|

| Frontend | React, JavaScript, CSS |

| Frontend Tooling | Vite, npm |

| Backend | Python, FastAPI |

| Database | SQLite, SQLAlchemy |

| Real-Time Communication | WebSockets |

| Authentication | JWT |

| Security | Password hashing, role-based access |

| Artificial Intelligence | Google Gemini API |

| API Documentation | FastAPI Swagger UI |

| Development Environment | Visual Studio Code |



\---



\## 🏗️ Project Architecture



```text

KRIKBUZZ-LIVE/

│

├── backend/

│   ├── ai\_service.py

│   ├── auth.py

│   ├── ball\_service.py

│   ├── create\_admin.py

│   ├── database.py

│   ├── live\_service.py

│   ├── main.py

│   ├── models.py

│   ├── moderation\_service.py

│   ├── prediction\_service.py

│   ├── routes\_auth.py

│   ├── routes\_chat.py

│   ├── routes\_matches.py

│   ├── routes\_predictions.py

│   ├── routes\_websocket.py

│   ├── scoreboard\_service.py

│   ├── security.py

│   ├── simulator\_service.py

│   └── websocket\_manager.py

│

├── frontend/

│   ├── public/

│   ├── src/

│   │   ├── assets/

│   │   ├── App.jsx

│   │   ├── App.css

│   │   ├── index.css

│   │   └── main.jsx

│   ├── package.json

│   └── vite.config.js

│

└── .gitignore

```



\---



\## ⚙️ Installation \& Setup



\### Prerequisites

\- Python 3.13 or compatible Python version.

\- Node.js and npm.

\- Git.

\- Visual Studio Code.



\### 1. Clone the Repository



```bash

git clone https://github.com/naazreen2312/krikbuzz-live.git

cd krikbuzz-live

```



\### 2. Backend Setup



```bash

cd backend

python -m venv .venv

```



Activate the environment on Windows:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install the backend dependencies required by the project.



Configure the necessary environment variables, including your Gemini API key and secure authentication settings.



Start the backend:



```bash

python -m uvicorn main:app --reload

```



Backend URL:



`http://127.0.0.1:8000`



API documentation:



`http://127.0.0.1:8000/docs`



\### 3. Frontend Setup



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Frontend URL:



`http://localhost:5173`



\---



\## 🔗 API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | `/api/health` | API health check |

| POST | `/api/auth/signup` | User registration |

| POST | `/api/auth/login` | User login |

| GET | `/api/matches` | Retrieve matches |

| GET | `/api/matches/{id}/balls` | Retrieve ball updates |

| WS | `/ws` | Real-time match updates |

| POST | `/api/matches/{id}/predictions` | Submit prediction |

| GET | `/api/matches/{id}/leaderboard` | Retrieve leaderboard |

| POST | `/api/matches/{id}/chat` | Send chat message |

| GET | `/api/matches/{id}/chat` | Retrieve chat history |

| POST | `/api/matches/{id}/ask` | Ask the AI assistant |

| POST | `/api/matches/{id}/simulate` | Start match simulation (Admin only) |



\---



\## 🔐 Security



\- Passwords are stored using secure password hashing.

\- JWT authentication protects authorized endpoints.

\- Admin-only operations are enforced on the backend.

\- Environment variables are used for sensitive configuration.

\- `.env`, virtual environments, database files and frontend dependencies are excluded through `.gitignore`.



\*\*Never commit API keys, passwords or private credentials to the repository.\*\*



\---



\## 🧪 Testing



The backend includes test scripts covering:



\- Authentication and access control.

\- Ball validation and scoreboard calculations.

\- WebSocket delivery and reconnection.

\- Prediction scoring.

\- Chat moderation and rate limiting.

\- AI commentary and answer guardrails.

\- Fallback behaviour.



Run applicable backend tests using:



```bash

python -m pytest

```



\---



\## 🌟 Future Enhancements



\- IPL and international match fixtures.

\- Integration with external cricket data providers.

\- Live match statistics and analytics.

\- Push notifications for important match events.

\- Progressive Web App support.

\- Enhanced AI-powered match insights.



\---



\## 👩‍💻 Developer



\*\*Project:\*\* Krikbuzz Live  

\*\*GitHub:\*\* \[naazreen2312](https://github.com/naazreen2312)  

\*\*Repository:\*\* \[Krikbuzz Live](https://github.com/naazreen2312/krikbuzz-live)



\---



\## 📄 License



This project is currently available for educational and demonstration purposes. A formal open-source license can be added separately.



\---



\*\*Krikbuzz Live – Every Ball. Every Moment. Every Fan. 🏏\*\*

