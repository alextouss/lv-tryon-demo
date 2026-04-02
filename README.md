# Virtual Try-On App

A web application that generates virtual clothing try-on images. Upload a photo of yourself and a garment — get back a composite image of you wearing it.

Built with **Google ADK** (Agent Development Kit), **Vertex AI**, and **FastAPI**, deployed on **GCP Cloud Run**.

---

## Architecture

```
                        +-------------------+
                        |     Browser       |
                        |  (upload form)    |
                        +--------+----------+
                                 |
                          POST /try-on
                     (person img + garment img)
                                 |
                        +--------v----------+
                        |     FastAPI       |
                        |   (app/main.py)   |
                        +--------+----------+
                                 |
                         generate_tryon()
                                 |
                        +--------v----------+
                        |    Vertex AI      |
                        | virtual-try-on-001|
                        +--------+----------+
                                 |
                          result image
                                 |
                        +--------v----------+
                        |     Browser       |
                        |  (displays result)|
                        +-------------------+


   +---------------------------------------------------+
   |  Google ADK Agent (Gemini 2.5 Flash)               |
   |  Available for styling advice & future extensions  |
   |  NOT in the image processing path                  |
   +---------------------------------------------------+
```

### Why this architecture?

The try-on model (`virtual-try-on-001`) is called **directly** from FastAPI, not routed through the LLM agent. We learned this the hard way:

> **Lesson:** Passing base64 image data through Gemini's session state inflated the context to 11.5M tokens and hit the token limit. Binary data should never flow through an LLM — call the vision model directly and let the LLM handle intent/conversation only.

The ADK agent (Gemini 2.5 Flash) exists in the project for:
- Future conversational features (styling advice, outfit recommendations)
- Demonstrating the ADK framework architecture
- Learning purposes

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | Vanilla HTML/CSS/JS | Upload UI — two file inputs, submit, result display |
| **Backend** | FastAPI + Uvicorn | API server, serves static files |
| **Try-on model** | Vertex AI `virtual-try-on-001` | Generates composite try-on images |
| **Agent framework** | Google ADK | Agent orchestration (Gemini 2.5 Flash) |
| **Deployment** | GCP Cloud Run | Serverless container hosting |
| **Auth** | GCP Application Default Credentials | Service account / user credentials |

---

## Project Structure

```
ADK_try_on/
├── tryon_agent/
│   ├── __init__.py           # Package init
│   ├── agent.py              # ADK agent (Gemini 2.5 Flash) — styling assistant
│   └── tools.py              # generate_tryon() — Vertex AI API call
├── app/
│   ├── __init__.py
│   ├── main.py               # FastAPI app (upload endpoint + static serving)
│   └── static/
│       └── index.html        # Upload UI
├── requirements.txt          # Python dependencies
├── Dockerfile                # Cloud Run container
├── .env                      # Local dev config (not committed)
├── .gitignore
├── CLAUDE.md                 # Project instructions for Claude Code
└── README.md                 # This file
```

---

## Key Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Try-on engine | Vertex AI (not FASHN.ai) | Everything stays in GCP — single billing, data sovereignty, no third-party dependency. Critical for luxury brands. |
| Image routing | Direct API call (not through LLM) | Passing images through Gemini hit the 1M token limit. Binary data should bypass the LLM. |
| Agent framework | Google ADK (kept in project) | Demonstrates agentic architecture, extensible for styling advice features later. |
| LLM model | Gemini 2.5 Flash | Sufficient for tool orchestration, fast, cost-effective. Pro would be overkill. |
| Deployment | Cloud Run | Scales to zero (cost), auto-scales under load, zero infra management. |
| Frontend | Vanilla HTML | No build step, minimal complexity. Not the point of this project. |

---

## Setup

### Prerequisites

- Python 3.10+ (3.9 works with warnings)
- GCP project with billing enabled
- Vertex AI API enabled
- `gcloud` CLI authenticated

### 1. GCP Setup

```bash
# Create project and enable APIs
gcloud projects create YOUR_PROJECT_ID
gcloud billing projects link YOUR_PROJECT_ID --billing-account=YOUR_BILLING_ACCOUNT
gcloud services enable aiplatform.googleapis.com --project=YOUR_PROJECT_ID

# Authenticate
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

### 2. Local Development

```bash
# Install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your project ID

# Run
python -m app.main
# Open http://localhost:8080
```

### 3. Deploy to Cloud Run

```bash
gcloud run deploy tryon-app \
  --source . \
  --region us-central1 \
  --project YOUR_PROJECT_ID \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID,GOOGLE_CLOUD_LOCATION=us-central1,GOOGLE_GENAI_USE_VERTEXAI=TRUE"
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_GENAI_USE_VERTEXAI` | Yes | Set to `TRUE` to use Vertex AI |
| `GOOGLE_CLOUD_PROJECT` | Yes | GCP project ID |
| `GOOGLE_CLOUD_LOCATION` | No | Default: `us-central1` |
