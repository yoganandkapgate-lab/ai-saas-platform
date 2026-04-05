# AI SaaS Platform — Full Project Context (Updated: 2026-04-05)

> Paste this file at the start of any new session to restore full context.

---

## Project Overview

**Universal AI SaaS Platform** for Indian businesses — WhatsApp bots, data analysis, workflow automation, and RAG knowledge base. Any industry, any client type.

**Pricing:** ₹5,000 one-time setup + ₹1,000/month

---

## Tech Stack

| Layer | Tech |
|---|---|
| Frontend | Next.js 14, Tailwind CSS, TypeScript |
| Bot Factory | Python FastAPI v0.2.0 (port 8000) |
| Dashboard API | Node.js Express (port 4002) |
| WhatsApp Gateway | Node.js Express (port 4001) |
| Database | PostgreSQL + pgvector |
| Cache / Queue | Redis |
| AI | Anthropic Claude API (with Llama fallback) |
| Payments | Razorpay |
| Automation | n8n workflows |
| Deployment | Vercel (frontend) + Railway (services) |
| Monorepo | pnpm workspaces |

---

## Project Structure

```
ai-saas-platform/
├── frontend/src/app/
│   ├── page.tsx              # Landing — 4 CTAs: Bot/Analyze/Automate/Marketplace
│   ├── onboard/page.tsx      # 5-step bot creation wizard
│   ├── pay/page.tsx          # Razorpay payment (real integration)
│   ├── analyze/page.tsx      # CSV/Excel upload → AI insights
│   ├── automate/page.tsx     # 6 workflow automation templates
│   ├── knowledge/page.tsx    # RAG catalog upload
│   ├── analytics/page.tsx    # Bot performance stats
│   ├── marketplace/page.tsx  # Bot template store
│   └── auth/page.tsx         # Login/Register
│
├── frontend/src/components/
│   ├── AuthProvider.tsx       # JWT auth context
│   └── ui/Button.tsx, Input.tsx
│
├── services/bot-factory/app/
│   ├── main.py               # FastAPI + rate limiting + Sentry
│   ├── config.py             # Redis, rate limiter config
│   ├── db.py                 # PostgreSQL async (asyncpg)
│   ├── db_auth.py            # Users/orgs auth DB
│   ├── tasks.py              # Celery async tasks
│   │
│   ├── routers/
│   │   ├── bots.py           # POST /intake (bg task), /generate, /status, /respond
│   │   ├── auth.py           # JWT register/login/refresh
│   │   ├── webhook.py        # WhatsApp webhook handler
│   │   ├── data_analysis.py  # POST /analyze/upload (CSV/Excel)
│   │   ├── workflows.py      # GET /templates, POST /deploy
│   │   ├── knowledge.py      # POST /kb/upload, GET/DELETE /{bot_id}
│   │   ├── analytics.py      # Bot performance stats
│   │   ├── marketplace.py    # Template store
│   │   └── self_healing.py   # Sentry → auto GitHub PR
│   │
│   ├── services/
│   │   ├── intake.py         # Save bot to PostgreSQL
│   │   ├── customizer.py     # Claude API → generate bot config
│   │   ├── intent_router.py  # 8 intents → correct agent
│   │   ├── analyzer.py       # pandas + Claude → data insights
│   │   ├── workflow_builder.py # 6 n8n templates + deploy API
│   │   ├── knowledge_base.py  # PDF/Excel/TXT extract + chunk + store
│   │   ├── kafka_client.py   # Message queue (zero dropped msgs)
│   │   ├── llm_router.py     # Claude → Llama fallback
│   │   └── vector_store.py   # pgvector embeddings
│   │
│   └── prompts/
│       ├── industries.py     # 10 industry templates
│       ├── sales_agent.py    # Price/product queries
│       ├── support_agent.py  # Complaints/issues
│       ├── lead_agent.py     # Custom orders/appointments
│       ├── marketing_agent.py # Offers/promotions
│       ├── operations_agent.py # Bookings/scheduling
│       └── analytics_agent.py # Business performance
│
├── services/dashboard-api/src/
│   ├── index.ts              # Mounts billing + errors routes
│   ├── routes/billing.ts     # Real Razorpay payment links
│   ├── routes/errors.ts      # Error tracking
│   └── services/alerter.ts   # SMTP email alerts
│
├── services/whatsapp-gateway/src/
│   ├── index.ts              # Express app
│   └── routes/webhook.ts     # Meta verify + message processing → bot-factory
│
├── packages/shared/src/db/connection.ts  # PostgreSQL schema + migrations
├── infra/docker-compose.yml  # postgres:16 + redis:7
├── n8n/templates/            # Jewelry bot workflow
├── .env.example              # All env vars documented
└── CONTEXT.md                # This file
```

---

## 10 Industries Supported

```
jewelry, restaurant, clinic, real_estate, salon,
coaching, retail, hotel, ecommerce, other
```
Each has: custom greeting, FAQs, fallback, sales/support/lead context.

---

## 6 AI Agents

| Agent | Handles |
|---|---|
| Sales | Price/product queries, upselling |
| Support | Complaints, returns, order issues |
| Lead | Custom orders, appointments, lead capture |
| Marketing | Offers, promotions, festive deals |
| Operations | Table/room/slot booking, scheduling |
| Analytics | Bot performance questions (for owner) |

## 8 Intent Types

`greeting` → `sales` → `support` → `lead` → `promotion` → `booking` → `faq` → `fallback`

---

## 4 Platform Domains

### Domain 1: WhatsApp Bots
- `POST /api/bots/intake` → saves to DB, triggers Claude generation in background
- `GET /api/bots/{id}/status` → poll: generating → ready
- `POST /api/bots/respond` → intent router → agent → reply
- Frontend: `/onboard` → `/pay`

### Domain 2: Data Analysis
- `POST /api/analyze/upload` → pandas reads CSV/Excel → Claude insights
- Returns: summary, 5 insights, 3 recommendations, chart suggestions
- Frontend: `/analyze`

### Domain 3: Workflow Automation (n8n)
- `GET /api/workflows/templates` → 6 pre-built templates
- `POST /api/workflows/deploy` → creates + activates n8n workflow
- Templates: lead_capture, instant_alert, daily_broadcast, form_confirmation, payment_receipt, complaint_alert
- Frontend: `/automate`

### Domain 4: RAG Knowledge Base
- `POST /api/kb/upload` → extract text from PDF/Excel/TXT → chunk → store in PostgreSQL
- Knowledge injected into agent prompts automatically
- Frontend: `/knowledge`

---

## Database Schema

```sql
customers        — id, business_name, whatsapp_number, email, status, razorpay_payment_id
bots             — id, customer_id, industry, description, products(JSONB), tone,
                   greeting_message, faqs(JSONB), fallback_message, status,
                   n8n_workflow_id, whatsapp_number, parameters(JSONB)
conversations    — id, bot_id, phone_number, messages(JSONB), outcome, rating
analytics_daily  — id, bot_id, date, conversation_count, leads_captured, avg_rating
bot_errors       — id, bot_id, error_type, error_message, status, resolved_at
usage_tracking   — id, customer_id, month, conversation_count
templates        — id, name, industry, description, default_greeting, default_faqs
bot_knowledge    — id, bot_id, source_file, chunk_index, chunk_text  ← RAG
```

---

## What Is COMPLETE

- [x] PostgreSQL connected (asyncpg)
- [x] Claude API integration (generates greeting, FAQs, fallback)
- [x] Background bot generation after intake
- [x] Status polling on frontend (3s interval → redirect to /pay)
- [x] Real Razorpay payment links
- [x] WhatsApp webhook (Meta verify + message processing)
- [x] 10 industry templates
- [x] 6 specialized AI agents
- [x] 8-intent router
- [x] Data analysis domain (CSV/Excel → insights)
- [x] Workflow automation (6 n8n templates)
- [x] RAG knowledge base (PDF/Excel/TXT upload)
- [x] JWT authentication
- [x] Rate limiting (slowapi + Redis)
- [x] LLM fallback (Claude → Llama)
- [x] Self-healing (Sentry → GitHub PR)
- [x] Marketplace page
- [x] Analytics page
- [x] pyproject.toml fixed (was UTF-16 corrupt)
- [x] vector_store.py syntax error fixed (extra parenthesis line 78)
- [x] marketplace.py encoding fixed (UTF-8)

## What Still Needs Work

- [ ] `.env` file (copy from `.env.example` and fill values)
- [ ] `pnpm db:migrate` — run migrations to create all tables
- [ ] `bot_knowledge` table needs to be added to connection.ts schema
- [ ] n8n self-hosted deployment on Railway
- [ ] Meta WhatsApp Business API application
- [ ] Razorpay account + live keys
- [ ] Claude API key
- [ ] Dashboard API billing webhook properly wired to update customer status
- [ ] Frontend auth middleware (middleware.ts) needs testing
- [ ] Kafka optional — can skip for MVP (graceful degradation needed)

---

## Environment Variables

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_saas
REDIS_URL=redis://localhost:6379

CLAUDE_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-sonnet-4-20250514
LOCAL_LLM_ENDPOINT=http://localhost:11434/api/generate
LOCAL_LLM_MODEL=llama3:8b

META_WHATSAPP_TOKEN=...
META_VERIFY_TOKEN=verify_token
META_APP_SECRET=...
META_PHONE_NUMBER_ID=...

N8N_BASE_URL=http://localhost:5678
N8N_API_KEY=...

RAZORPAY_KEY_ID=...
RAZORPAY_KEY_SECRET=...

JWT_SECRET=your-secret-key-min-32-chars
SENTRY_DSN=...

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=...
SMTP_PASS=...
ALERT_EMAIL_TO=...

NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_DASHBOARD_URL=http://localhost:4002
FRONTEND_URL=http://localhost:3000
BOT_FACTORY_URL=http://localhost:8000
```

## Run Commands

```bash
# Infrastructure
docker compose -f infra/docker-compose.yml up -d

# All services
pnpm dev

# Individual
pnpm dev:frontend    # Next.js → localhost:3000
pnpm dev:gateway     # WhatsApp Gateway → localhost:4001
pnpm dev:dashboard   # Dashboard API → localhost:4002
cd services/bot-factory && uvicorn app.main:app --reload  # → localhost:8000
```
