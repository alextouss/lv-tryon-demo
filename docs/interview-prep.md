# AI Product Manager Interview Prep — Louis Vuitton

## Your Story

You built a working virtual try-on prototype in a few hours using Google's Agent Development Kit and Vertex AI. You can demo it. You hit real engineering problems (token overflow, architecture trade-offs) and solved them with product judgment. That's the signal: you can bridge AI engineering and product strategy.

---

## A. Technical Knowledge You Should Demonstrate

### How Virtual Try-On Works

**The pipeline:**
1. Input: a person photo + a garment photo
2. The model segments the person (body pose, shape) and the garment (shape, texture, drape)
3. It warps the garment to match the person's body geometry
4. It composites the result with realistic lighting, shadows, and occlusion

**Key models in the space:**
- **Vertex AI `virtual-try-on-001`** — Google's own, runs on GCP, no third-party dependency
- **IDM-VTON** — Open-source SOTA, can self-host on GPU instances
- **FASHN.ai** — Third-party API, $0.075/image, fastest integration
- **Kling, Kolors** — Chinese models, strong quality but data residency concerns

**What makes it hard:**
- Complex garments (layering, patterns, sheer fabrics)
- Diverse body types and poses
- Maintaining garment details (logos, embroidery, texture) — critical for luxury
- Hands/arms occlusion
- Output resolution for e-commerce (needs to look real at 1080p+)

### Google ADK (Agent Development Kit)

**What it is:** An open-source Python framework for building AI agents. Agents = LLMs + tools + orchestration.

**When to use ADK:**
- Multi-step workflows that need LLM reasoning (intent detection, planning)
- Conversational interfaces where the agent decides which tools to call
- Multi-agent systems (coordinator delegates to specialists)

**When NOT to use ADK:**
- Simple API-to-API pipelines (just use FastAPI)
- Binary data processing (images, audio) — don't route through the LLM
- Latency-critical paths where LLM inference adds unacceptable delay

**Your lesson from this build:** We initially tried routing images through the ADK agent's session state. Gemini saw 11.5M tokens of base64 and hit the token limit. The fix: call Vertex AI's try-on model directly, keep the agent for conversation/intent only. **This is a universal pattern — LLMs handle intent, not bytes.**

### Vertex AI Ecosystem

- **Gemini models** — 2.5 Flash (fast/cheap), 2.5 Pro (reasoning), 3.1 Pro (preview, agentic)
- **Imagen** — Image generation, editing, virtual try-on
- **`virtual-try-on-001`** — Dedicated model for fashion try-on
- **Cloud Run** — Deploy containers, auto-scale, scales to zero
- **Pricing** — Pay per prediction, no upfront. Try-on ~$0.02-0.05/image at scale

### Cloud Run for AI Apps

- **Scales to zero** — no cost when idle (good for demos and low-traffic MVPs)
- **Auto-scales** — handles traffic spikes without config
- **Cold start** — ~5s, mitigated with `min-instances=1` for production
- **Max request timeout** — up to 60 min (important for slow model inference)
- **GPU support** — available for self-hosted models (not needed with Vertex AI)

---

## B. Product Thinking for Luxury Fashion + AI

### User Journeys for Virtual Try-On at LV

**1. E-commerce (highest impact)**
- Browse louisvuitton.com → see a product → "Try it on" button
- Upload selfie or use saved photo → see yourself in the garment
- **Conversion hypothesis:** Reduces "will it look good on me?" hesitation
- **Metric:** A/B test conversion rate with/without try-on

**2. In-store kiosk / magic mirror**
- Walk up to a screen → camera captures you → browse garments on screen
- See yourself wearing different items without changing clothes
- **Value:** Try more items → larger basket size → premium experience
- **Metric:** Items tried per session, basket size lift

**3. Mobile app (AR)**
- Open LV app → point camera at yourself → select garment → live AR overlay
- Share on social media → organic brand awareness
- **Metric:** App engagement, social shares, time in app

**4. Clienteling tool (sales associate)**
- SA uploads client photo → shows them outfits remotely via WhatsApp/WeChat
- "Here's how the new collection would look on you, Madame Chen"
- **Value:** Personalized outreach at scale, especially for VIC (Very Important Clients)
- **Metric:** Remote consultation conversion rate

### Success Metrics

| Metric | What it measures | Target |
|--------|-----------------|--------|
| **Conversion lift** | Does try-on increase purchase? | +5-15% on try-on users |
| **Return rate reduction** | Does seeing yourself reduce "didn't look like expected" returns? | -10-20% |
| **Engagement time** | Are users spending more time with products? | +30s per product view |
| **Try-on adoption** | What % of PDP visitors use try-on? | 10-20% within 6 months |
| **NPS/CSAT** | Does it improve brand perception? | Track vs. control |

### Edge Cases and Failure Modes

**Must handle well (luxury brand reputation at stake):**
- Diverse skin tones — model must work accurately across all complexions
- Plus-size and non-standard body types — inclusive representation
- Garment details — LV monogram, leather grain, stitching must be preserved
- Accessories interaction — how does the garment look with a bag, belt, scarf?

**Known limitations to manage:**
- Transparent/sheer fabrics render poorly
- Complex layering (jacket over shirt over scarf) is hard
- Very loose or draped garments (kimono, cape) are challenging
- Shoes/footwear try-on is a different problem entirely

**Mitigation strategy:**
- Curate which products get "try it on" (start with tops, expand)
- Quality gate: only show results above a confidence threshold
- Fallback: "styled on a similar body type" gallery if try-on fails

### Privacy and Data Considerations

**Critical for luxury:**
- **Client photos are sensitive** — VIC clients do NOT want their photos stored, leaked, or used for training
- **GDPR/data residency** — process in EU region, don't send to US APIs
- **No third-party APIs** — this is why Vertex AI (in your own GCP project) beats FASHN/Kling
- **Ephemeral processing** — process image, return result, delete immediately. No storage.
- **Consent UX** — clear opt-in, explain what happens to their photo

**Talking point:** "When I chose Vertex AI over third-party APIs, data sovereignty was the deciding factor. A luxury client's photo should never leave your infrastructure."

### Competitive Landscape

| Brand | What they do | Status |
|-------|-------------|--------|
| **Zara** | AR try-on in app (basic overlay) | Live, limited |
| **Gucci** | AR shoes/sneakers via app | Live, good execution |
| **Burberry** | AR shopping lens on social | Live |
| **Amazon** | Virtual try-on for shoes | Live at scale |
| **Walmart** | Acquired Zeekit for apparel try-on | Live, mediocre quality |
| **Kering (Gucci parent)** | Investing in AI across brands | Strategic priority |

**LV's advantage:** Brand = quality. If LV does try-on, it must be the best. Photorealistic, not gimmicky AR. That's the product bar.

---

## C. Questions to Ask the Interviewer

### About the Role
- "What does the AI PM team look like today? How many engineers, designers, data scientists?"
- "Is this role focused on a specific product surface (e-commerce, in-store, app) or cross-cutting?"
- "What's the relationship between the AI team and the Maisons (brands)?"

### About the Product
- "Has LV already experimented with virtual try-on? What was learned?"
- "Which products are the priority for AI features? Ready-to-wear, leather goods, shoes?"
- "How do you think about build vs. buy for AI capabilities?"

### About Success
- "What does success look like for this role in the first 6 months?"
- "How are AI product decisions made — is there a centralized AI strategy or does each Maison decide?"
- "What's the biggest challenge the AI team faces right now?"

### Showing Strategic Thinking
- "I notice most luxury competitors treat AR/try-on as a marketing gimmick. Is LV thinking about it as a conversion tool instead?"
- "How does the client data strategy intersect with AI features? Is there a unified client profile?"

---

## D. Talking Points From This Build

### "I built a working prototype"
- "To prepare for this conversation, I built a virtual try-on prototype using Google ADK and Vertex AI. It takes a person photo and a garment photo and generates a composite. I can demo it."
- Shows: hands-on technical fluency, initiative, product intuition

### The Token Overflow Bug (architectural judgment)
- "My first design routed images through the LLM agent. It hit an 11M token limit because base64 images are enormous. The fix: call the vision model directly, use the LLM only for intent and conversation."
- Shows: you understand LLM architecture limits, you debug systematically, you know when NOT to use an LLM

### Data Sovereignty Choice
- "I chose Vertex AI over faster third-party APIs specifically because client photos should never leave your infrastructure. For a luxury brand, that's non-negotiable."
- Shows: product judgment balancing speed vs. compliance, understands luxury customer expectations

### Agent Framework for Extensibility
- "I kept Google ADK in the architecture even though the MVP doesn't need it. The next version would add a styling agent — 'what goes well with this jacket?' — and ADK makes that a configuration change, not a rewrite."
- Shows: thinks in platform terms, plans for iteration, doesn't over-engineer the first version

---

## E. Quick-Fire Answers

**"Why AI for luxury fashion?"**
→ Personalization at scale. Luxury is about the personal relationship. AI lets you give every client the VIC experience.

**"What's the risk of AI in luxury?"**
→ Uncanny valley. If the try-on looks fake, it cheapens the brand. Quality threshold is non-negotiable. Better to not ship than to ship bad.

**"Build or buy for try-on?"**
→ Buy the model (Vertex AI, or fine-tune open-source), build the product layer. The model is commodity; the user experience, data strategy, and brand integration are the moat.

**"How would you measure ROI?"**
→ A/B test try-on on/off for a product category. Primary metric: conversion rate. Secondary: return rate, engagement time. Run for 4-8 weeks with statistical significance.

**"What would you build after try-on?"**
→ AI styling assistant. "You bought this bag — here are 3 outfits that go with it." Combines try-on with product graph and client purchase history. That's where the real LTV lift comes from.
