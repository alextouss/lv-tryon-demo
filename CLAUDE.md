# ADK Virtual Try-On

## Project Overview
Virtual clothing try-on web app on GCP.
- **Try-on model**: Vertex AI `virtual-try-on-001` (called directly from FastAPI)
- **Agent LLM**: Gemini 2.5 Flash via Google ADK (for future conversational features)
- **Deployment**: Vercel (primary) + GCP Cloud Run (Dockerfile)
- **GCP Project**: `converteo-poc-assurbot`

## Architecture
```
Browser (public/index.html) → POST /api/try-on → FastAPI (index.py) → generate_tryon() → Vertex AI virtual-try-on-001 → result image
```

**Important:** Images go directly to Vertex AI, NOT through the LLM agent. Passing base64 through Gemini's session state hit the 1M token limit (11.5M tokens). The ADK agent is available for future conversational features but is not in the image processing path.

## Project Structure
```
ADK_try_on/
├── index.py              # FastAPI entrypoint for Vercel
├── public/
│   └── index.html        # Upload UI (served by Vercel CDN)
├── tryon_agent/
│   ├── __init__.py       # from . import agent
│   ├── agent.py          # ADK agent (Gemini 2.5 Flash) — styling assistant
│   └── tools.py          # generate_tryon() — direct Vertex AI call
├── app/
│   ├── main.py           # FastAPI app for local dev / Cloud Run
│   └── static/
│       └── index.html    # Upload UI (local dev)
├── docs/
│   └── interview-prep.md # AI PM interview prep for Louis Vuitton
├── vercel.json
├── requirements.txt
├── Dockerfile            # Cloud Run deployment
└── .env                  # NEVER commit
```

## Environment Variables
- `GOOGLE_GENAI_USE_VERTEXAI=TRUE`
- `GOOGLE_CLOUD_PROJECT=converteo-poc-assurbot`
- `GOOGLE_CLOUD_LOCATION=us-central1`
- `GCP_CREDENTIALS_JSON` — (Vercel only) ADC credentials JSON for serverless auth

## Commands
- `python -m app.main` — Run locally at http://localhost:8080
- `vercel --prod --yes` — Deploy to Vercel
- `gcloud run deploy` — Deploy to Cloud Run

## Key Decisions
- **Direct Vertex AI call** (not through LLM) — binary data must bypass the LLM to avoid token limits
- **Vertex AI try-on** (not FASHN.ai) — everything in GCP, data sovereignty, single billing
- **Google ADK kept in project** — extensible for styling advice, demonstrates agent architecture
- **Gemini 2.5 Flash** — sufficient for orchestration, fast and cheap
- **Vercel for hosting** — instant deploys, CDN for static assets, Python serverless for API

## Gotchas
- **Never pass images through ADK session state** — base64 inflates token count to millions
- **`google.genai.types.Part.from_text()`** requires keyword arg: `Part.from_text(text="...")`
- **Vercel + FastAPI**: No `functions` glob in vercel.json — framework detection handles it
- **Vercel root route**: Must define `GET /` in FastAPI (redirect to `/index.html`)
- **GCP org policy**: `converteo-poc-assurbot` blocks SA key creation — use ADC credentials JSON instead
