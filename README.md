# Agentora — Multi-Business AI Support & Sales Platform

Agentora lets a local business — a hotel, cafe, clinic, restaurant or property
dealer — turn its own website content and PDFs into an AI support & sales
assistant. The assistant answers customers 24/7 in English and Roman Urdu from
the business's own knowledge base, captures leads, flags unanswered questions
for human handover, and shows every chat and lead in an owner dashboard.

> The included **DEMO Grand Hotel** is a clearly-labeled demo business with
> sample knowledge so you can try the chat immediately. It is not a real
> hotel, and this project has no customers or traction claims.

## Honest AI limits (read this first)

- **Default mode — TF-IDF retrieval:** with no API key configured, Agentora
  chunks your documents, indexes them with TF-IDF (scikit-learn), retrieves
  the best-matching chunks for each question, and returns an *extractive*
  answer with citations to the source document. It does not generate new
  wording and it does not answer from outside your knowledge base.
- **LLM RAG mode — only with your key:** if you set `GEMINI_API_KEY` or
  `OPENAI_API_KEY` in the backend environment, the retrieved chunks are sent
  to that provider to generate a natural answer grounded in your documents.
  If the provider call fails, Agentora falls back to the extractive answer.
- Weak matches are logged as **unanswered** and the chat is flagged
  **needs human** instead of inventing an answer.
- **WhatsApp is not live.** The public chat API is WhatsApp-ready in shape,
  but connecting WhatsApp requires the official WhatsApp Cloud API / a BSP
  with business verification and per-conversation costs. That is roadmap,
  not a shipped feature.

## Features

- Register/login with JWT auth and PBKDF2-hashed passwords
- Multi-tenant isolation: each business only ever sees its own documents,
  chats, leads and analytics (covered by tests)
- Knowledge base: paste text or upload a PDF; automatic chunking and indexing
- Public chat API per business slug, with sessions, citations and confidence
- Lead capture: explicit form endpoint plus automatic detection of an email
  or phone number mentioned in chat
- Chats inbox with unanswered / needs-human flags
- Analytics: total chats, messages, leads, unanswered, needs-human,
  documents and top questions
- React owner dashboard + landing page with a live demo chat widget
- Standalone embeddable widget (`widget/agentora-widget.js`) + demo page
- Flutter owner app code (`mobile/`): login, dashboard, leads, chats
- SQLite by default for local demo; PostgreSQL via `DATABASE_URL`
  (docker-compose provides a pgvector-enabled Postgres for the roadmap
  embedding store; the current retrieval is TF-IDF, not pgvector)

## Architecture

```mermaid
flowchart LR
    Customer[Customer on website] --> Widget[Embed widget / React demo chat]
    Widget --> API[FastAPI backend]
    Owner[Business owner] --> Dash[React dashboard]
    Owner --> Mobile[Flutter owner app]
    Dash --> API
    Mobile --> API
    API --> Auth[JWT auth + tenant isolation]
    API --> KB[Documents -> chunks -> TF-IDF index]
    API --> DB[(SQLite local / PostgreSQL via DATABASE_URL)]
    KB -. optional, only with API key .-> LLM[Gemini / OpenAI RAG generation]
    API --> Leads[Leads + unanswered logging]
```

## Tech stack

FastAPI · SQLAlchemy · scikit-learn (TF-IDF) · pypdf · React + Vite ·
Flutter · Docker · pytest

## Run it locally

Backend (terminal 1):

```bash
cd backend
python3 -m venv ../.venv
../.venv/bin/pip install -r requirements.txt
DATABASE_URL="sqlite:///./agentora.db" SEED_DEMO=true ../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the landing page has a live demo chat for the
DEMO Grand Hotel. API docs are at http://127.0.0.1:8000/docs and health at
http://127.0.0.1:8000/health.

**Demo login:** `demo@agentora.example` / `Demo1234!`
(clearly-labeled demo account, seeded only when `SEED_DEMO=true`)

Widget demo: start the backend, then open `widget/demo.html` in a browser.

Flutter owner app (code included; not built in this repo's CI):

```bash
cd mobile
flutter pub get
flutter run --dart-define=AGENTORA_API=http://10.0.2.2:8000
```

## Docker

```bash
docker compose up --build
```

This starts PostgreSQL (pgvector image) and the API on port 8000.
Change `JWT_SECRET` and the database password before any real deployment.

## Tests

```bash
cd backend
../.venv/bin/python -m pytest tests -q
```

The suite covers auth, tenant isolation, chunking/retrieval, chat answers
with citations, unanswered logging, lead capture and analytics.

## API overview

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account + business |
| POST | `/api/auth/login` | Login, returns JWT |
| GET | `/api/me` | Current user + business |
| GET/POST/DELETE | `/api/documents` | Manage knowledge documents |
| POST | `/api/documents/upload-pdf` | Upload a PDF into the knowledge base |
| GET | `/api/public/{slug}/config` | Public widget configuration |
| POST | `/api/public/{slug}/chat` | Customer chat (answer, citations, lead detection) |
| POST | `/api/public/{slug}/leads` | Explicit lead capture |
| GET | `/api/chats` | Owner chats inbox |
| GET | `/api/leads` | Owner leads list |
| GET | `/api/analytics` | Owner analytics |

## Screenshots

Real screenshots of the running app with the clearly-labeled DEMO Grand Hotel
seed data (1440×1000).

### Landing page with live DEMO chat

![Agentora landing page with DEMO chat answering a room-price question](screenshots/landing.png)

### Owner dashboard overview

![Agentora dashboard overview with chats, leads, unanswered and top questions](screenshots/dashboard.png)

### Knowledge base

![Agentora knowledge base with DEMO documents, text paste and PDF upload](screenshots/knowledge.png)

### Leads captured from chat

![Agentora leads page with a DEMO lead captured from chat](screenshots/leads.png)

### Widget embed & live demo

![Agentora widget embed code and live demo chat with source citation](screenshots/widget-demo.png)

A LinkedIn launch image and a captioned demo video are also in `linkedin/` —
the video is a captioned walkthrough graphic using the real demo flow and
answers, not a screen recording, and it is labeled as such in the post
caption file.

## Roadmap

- Official WhatsApp Cloud API integration (business verification + costs)
- Embedding retrieval with pgvector alongside TF-IDF
- Website URL importer for the knowledge base
- Team seats, roles and billing
- Human reply from the chats inbox

## License

MIT — see `LICENSE`.
