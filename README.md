# 🌾 BoloSaathi – Voice-First Government Scheme Assistant

**BoloSaathi** is a voice-first government scheme information assistant designed to help Indian farmers and rural citizens discover and understand government schemes through simple voice or text conversations.

Instead of navigating multiple government portals, users can ask questions in natural language and receive information about scheme benefits, eligibility criteria, required documents and application procedures.

---

## 🚀 Problem Statement

Many farmers face difficulties accessing government scheme information because:

- Information is distributed across multiple government portals.
- Eligibility requirements can be difficult to understand.
- Application procedures and document requirements are often confusing.
- Language and digital literacy barriers limit access to information.

## 💡 Our Solution

BoloSaathi aims to make government scheme information easier to access through a conversational interface.

Users can:

- Ask questions using voice or text.
- Discover relevant government schemes.
- Understand scheme benefits and eligibility.
- Find required documents.
- Learn how to apply.
- Ask follow-up questions without repeating the scheme name.
- Access official source links for further verification.

## ✨ Key Features

| Feature | Description |
|---|---|
| Voice Interaction | Ask questions using the browser microphone |
| Text Interaction | Type questions as an alternative |
| Language Selection | English and Hindi interface options |
| Scheme Discovery | Search the bundled government scheme catalogue |
| Eligibility Guidance | Understand available eligibility information |
| Benefits Information | Explore scheme benefits |
| Document Guidance | Find required documents |
| Application Guidance | Understand application procedures |
| Contextual Conversations | Ask follow-up questions about the previously discussed scheme |
| Official Sources | Access official scheme information links |
| Voice Output | Listen to responses using browser speech synthesis |

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- Web Speech API
- Browser SpeechSynthesis API

### Backend
- Python
- FastAPI
- Pydantic
- SQLAlchemy

### Database
- SQLite

### Infrastructure
- Docker
- Docker Compose
- Nginx

## 🏗️ Project Architecture

```text
BoloSathi/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── chat.py
│   │   │   ├── schemes.py
│   │   │   └── health.py
│   │   │
│   │   ├── database/
│   │   │   ├── connection.py
│   │   │   ├── models.py
│   │   │   └── seed.py
│   │   │
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── intent_handler.py
│   │   │   ├── scheme_retriever.py
│   │   │   ├── response_builder.py
│   │   │   └── conversation_manager.py
│   │   │
│   │   └── main.py
│   │
│   ├── data/
│   │   └── national_schemes.json
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
│
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── DOCKER_SETUP.md
└── README.md
```

## ⚙️ Getting Started

### Prerequisites

Install:

- Docker Desktop (Windows/macOS) or Docker Engine (Linux).
- Docker Compose v2.

### Run the Application

Clone the repository:

```bash
git clone https://github.com/mani6409/BoloSathi.git
```

Enter the project directory:

```bash
cd BoloSathi
```

Start the complete application:

```bash
docker compose up --build
```

Open the application:

**http://localhost:8080**

No paid AI API key or `.env` file is required for the current prototype.

### Stop the Application

```bash
docker compose down
```

### Run in Background

```bash
docker compose up -d --build
```

### View Logs

```bash
docker compose logs -f
```

### Check Running Containers

```bash
docker compose ps
```

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend health |
| GET | `/api/schemes` | Retrieve available schemes |
| GET | `/api/schemes/{id}` | Retrieve scheme details |
| POST | `/api/chat` | Send a conversational query |

### Example Chat Request

```json
{
  "message": "Tell me about PM Kisan",
  "language": "en",
  "conversation_id": "demo-session-01"
}
```

### Example Follow-up Request

```json
{
  "message": "What documents are required?",
  "language": "en",
  "conversation_id": "demo-session-01"
}
```

The conversation identifier allows the backend to retain the previously discussed scheme context.

## 🧠 How It Works

1. A user asks a question through voice or text.
2. The frontend sends the message to the FastAPI backend.
3. The intent handler identifies the type of question.
4. The scheme retriever searches the local scheme catalogue.
5. The response builder prepares an answer using available scheme information.
6. The frontend displays the answer.
7. The user can listen to the answer using browser speech synthesis.
8. Follow-up questions can use the previous conversation context.

## 🧪 Testing

Run backend tests locally:

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

The current backend test suite covers health checks, scheme retrieval, chat responses and follow-up context.

## 🔐 Data Accuracy & Limitations

BoloSaathi is currently a prototype.

- The bundled catalogue contains a starter collection of 32 scheme records.
- It is not an exhaustive database of all Indian central and state government schemes.
- Some scheme records have historical verification dates and are marked Unverified.
- Scheme eligibility, benefits, application windows and state participation can change.
- Users should verify information through the linked official government sources.
- The application does not submit government applications or guarantee eligibility or benefits.
- Chat responses currently use keyword-based retrieval and response templates rather than a hosted LLM.
- Voice recognition depends on browser support and microphone permissions.
- Hindi voice input and output depend on available browser speech capabilities.

## 🌱 Future Scope

- Expand the catalogue with verified central, state and Union Territory schemes.
- Improve regional language support.
- Integrate more reliable speech recognition.
- Introduce multilingual conversational AI.
- Improve scheme matching using semantic search.
- Add location-aware scheme discovery.
- Provide more personalized guidance based on user-provided information.

## 🎯 Vision

Our vision is to make government scheme information accessible to every farmer, regardless of their digital literacy or technical knowledge.

**BoloSaathi – Apni Bhasha Mein, Aasaan Jaankari.**

---

## 👨‍💻 Project Information

**Project:** BoloSaathi  
**Category:** AI for Social Impact / GovTech  
**Focus:** Agriculture, Accessibility and Digital Inclusion  
**GitHub:** https://github.com/mani6409/BoloSathi

