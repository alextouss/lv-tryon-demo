# ADK Virtual Try-On

## Project Overview
Virtual clothing try-on web app on GCP.
- **Try-on model**: Vertex AI `virtual-try-on-001` (called directly from FastAPI)
- **Agent LLM**: Gemini 2.5 Flash via Google ADK (for future conversational features)
- **Deployment**: GCP Cloud Run
- **GCP Project**: `lv-tryon-demo`

## Architecture
```
Browser (upload form) → FastAPI (app/main.py) → generate_tryon() → Vertex AI virtual-try-on-001 → result image
```

**Important:** Images go directly to Vertex AI, NOT through the LLM agent. Passing base64 through Gemini's session state hit the 1M token limit (11.5M tokens). The ADK agent is available for future conversational features but is not in the image processing path.

## Project Structure
```
ADK_try_on/
├── tryon_agent/
│   ├── __init__.py       # from . import agent
│   ├── agent.py          # ADK agent (Gemini 2.5 Flash) — styling assistant
│   └── tools.py          # generate_tryon() — direct Vertex AI call
├── app/
│   ├── main.py           # FastAPI app (POST /try-on + serves index.html)
│   └── static/
│       └── index.html    # Upload UI
├── requirements.txt
├── Dockerfile
└── .env                  # NEVER commit
```

## Environment Variables
- `GOOGLE_GENAI_USE_VERTEXAI=TRUE`
- `GOOGLE_CLOUD_PROJECT=lv-tryon-demo`
- `GOOGLE_CLOUD_LOCATION=us-central1`

## Commands
- `python -m app.main` — Run locally at http://localhost:8080
- `gcloud run deploy` — Deploy to Cloud Run

## Key Decisions
- **Direct Vertex AI call** (not through LLM) — binary data must bypass the LLM to avoid token limits
- **Vertex AI try-on** (not FASHN.ai) — everything in GCP, data sovereignty, single billing
- **Google ADK kept in project** — extensible for styling advice, demonstrates agent architecture
- **Gemini 2.5 Flash** — sufficient for orchestration, fast and cheap
- **Cloud Run** — scales to zero, auto-scales, pay-per-use
