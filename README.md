# dnd-game - Starter scaffold

Services:
- Express gateway: http://localhost:3000
- FastAPI inference: http://localhost:8001
- Frontend (Vite): http://localhost:5173

Quick start (requires Docker):

```bash
docker compose up --build
```

Express proxies `/api/infer` to the FastAPI inference service which streams SSE-style chunks. The frontend is a minimal Vite + React app using Redux Toolkit.
