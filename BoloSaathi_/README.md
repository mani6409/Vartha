# BoloSaathi

Voice-first government scheme discovery prototype for farmers and rural citizens.

## Run with Docker (recommended)

Requirements: Docker Desktop or Docker Engine with Docker Compose v2.

```bash
docker compose up --build
```

Open **http://localhost:8080**.

The frontend is served by Nginx and proxies `/api/*` requests to FastAPI. SQLite is persisted in the `bolosaathi_data` Docker volume. No paid API key or `.env` file is required.

## Useful commands

```bash
docker compose up -d --build
docker compose logs -f
docker compose ps
docker compose down
# WARNING: removes the persistent SQLite data volume
docker compose down -v
```

## Local development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend (in another terminal):

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api` to `http://localhost:8000`.

## API

- `GET /api/health`
- `GET /api/schemes`
- `GET /api/schemes/{id}`
- `POST /api/chat`

## Important limitations

This is a prototype with a bundled starter catalogue, not an exhaustive or live government database. Scheme details and verification dates may be outdated. Users must check the linked official source for current state participation, eligibility, dates, documents and application procedures. The app does not submit applications or guarantee eligibility or benefits.

Voice input depends on browser speech-recognition support and microphone permission; text input is the fallback. Browser speech features work best on localhost or HTTPS in supported browsers.
