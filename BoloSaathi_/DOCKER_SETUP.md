# Docker setup and evaluator instructions

Run from the repository root:

```bash
docker compose up --build
```

Open `http://localhost:8080`. Nginx serves the frontend and proxies `/api/*` to FastAPI at `backend:8000`. SQLite persists in the named Docker volume `bolosaathi_data`.

Verify:

```bash
docker compose ps
curl http://localhost:8080/api/health
curl http://localhost:8080/api/schemes
```

Stop without deleting database data:

```bash
docker compose down
```

Destructive reset (also deletes the database volume):

```bash
docker compose down -v
```

## Prototype limitations

- The bundled catalogue is a starter dataset, not a comprehensive live government database.
- Several records have old verification dates; check official sources before relying on details.
- Chat uses keyword-based retrieval and response templates, not a hosted LLM.
- Voice recognition depends on browser support and microphone permissions. Typing is available as fallback.
- Hindi speech features depend on installed browser voices and recognition support.
- This is a local demo setup, not production security hardening.
