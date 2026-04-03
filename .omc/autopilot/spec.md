# AI Agent SaaS Platform — Technical Spec
**Date:** 2026-04-03
**Status:** Approved for planning

---

## Assumptions (Explicit)

| # | Assumption | Reason |
|---|-----------|--------|
| 1 | "Autonomous" = guided wizard + AI customization (not arbitrary code generation) | MVP realism |
| 2 | WABA access is pending (apply immediately) | Hard blocker |
| 3 | Infrastructure budget: <$100/month until first revenue | Bootstrap startup |
| 4 | Languages: English + Hindi for MVP | Indian market |
| 5 | Self-healing = alert + suggested fix in dashboard (NOT auto-deploy to prod) | Safety |
| 6 | Marketplace MVP = static page with 3 templates + "Contact us" button | MVP scope |
| 7 | Founder = CS student with Claude Code, ~20hrs/week available | Timeline |

---

## 1. Architecture Overview

```
┌──────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vercel)                          │
│   Next.js 14 App Router                                       │
│   ├── Landing Page + Pricing                                  │
│   ├── Marketplace (template store)                            │
│   ├── Onboarding Wizard (guided bot builder)                  │
│   └── Customer Dashboard (analytics + settings + alerts)      │
└───────────────────────┬──────────────────────────────────────┘
                        │ REST API (HTTPS)
┌───────────────────────▼──────────────────────────────────────┐
│                   SERVICE LAYER (Railway)                     │
│                                                               │
│  ┌─────────────────────┐   ┌──────────────────────────────┐  │
│  │  bot-factory/       │   │   whatsapp-gateway/          │  │
│  │  (Python FastAPI)   │   │   (Node.js Express)          │  │
│  │                     │   │                              │  │
│  │  - Intake processor │   │  - Meta Cloud API webhook    │  │
│  │  - Template engine  │   │  - Message router            │  │
│  │  - Claude AI engine │   │  - Session manager (Redis)   │  │
│  │  - n8n deployer     │   │  - Rate limiter              │  │
│  │  - Error detector   │   │  - Delivery tracker          │  │
│  └──────────┬──────────┘   └──────────────┬───────────────┘  │
│             │                             │                   │
│  ┌──────────▼─────────────────────────────▼───────────────┐  │
│  │              dashboard-api/ (Node.js Express)           │  │
│  │  - Analytics API    - Billing (Razorpay)                │  │
│  │  - Alert system     - 15-day feedback loop              │  │
│  │  - Self-heal alerts - Multi-domain router               │  │
│  └────────────────────────────┬────────────────────────────┘  │
│                               │                               │
│  ┌────────────────────────────▼────────────────────────────┐  │
│  │                 shared/                                  │  │
│  │   PostgreSQL (data)    Redis (sessions + queue)          │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘

External: n8n (self-hosted Railway) | Meta Cloud API | Claude API | Razorpay
```

---

## 2. Autonomous Agent Builder

### What "Autonomous" Means in MVP
NOT arbitrary code generation. IS: guided conversation → template selection → AI parameter filling → n8n workflow generation → deployment.

### Flow
```
Step 1: INTAKE (User types problem in plain English/Hindi)
  Input: "Mujhe jewelry shop ke liye WhatsApp bot chahiye
          jo customer ko price bataye aur order le"
  
Step 2: DOMAIN ROUTER (Claude API, 1 call)
  Classifies into: whatsapp_bot | data_analysis | workflow_automation
  Extracts: industry, key features needed, tone preference

Step 3: TEMPLATE SELECTOR
  Matches to best template from library
  Confidence score: if <70%, asks clarifying question

Step 4: AI CUSTOMIZER (Claude API, max 3 calls)
  Fills template parameters:
  - Business name, products, prices
  - FAQs from user input
  - Tone (formal/friendly/hinglish)
  - Custom flows

Step 5: VALIDATOR
  - Check n8n workflow against known-good node registry
  - Check WhatsApp message content against Meta policy rules
  - Max 20 nodes per workflow (Tier 1: max 5 flows, Tier 2: max 15)
  - NEVER deploy unvalidated workflow

Step 6: DEPLOYER
  - Push workflow to n8n via API
  - Connect to customer's WhatsApp number
  - Run test message (internal)
  - Mark as LIVE

Total time target: <5 minutes
Claude API cost ceiling: Tier 1 = 5 calls max, Tier 2 = 15 calls max
```

### Claude API Call Budget
```
Tier 1: Max 5 Claude calls per bot generation (~$0.10-0.50)
Tier 2: Max 15 Claude calls (~$0.50-2.00)
Tier 3: Unlimited
```

---

## 3. Multi-Domain Problem Solving

### MVP: Exactly 3 Domains (no more)

```
DOMAIN 1: WHATSAPP BOT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Use case: Customer service, lead capture, FAQ, orders
Tech: n8n + Meta Cloud API + Claude
Industries: Jewelry, Real Estate, Coaching (+ custom)
Delivery: <5 minutes

DOMAIN 2: DATA ANALYSIS REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Use case: Upload CSV/Excel → AI analyzes → PDF report
Tech: Python (pandas + Claude) → PDF generation
Example: "Mere sales data se weekly report banao"
Delivery: <10 minutes per report

DOMAIN 3: WORKFLOW AUTOMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Use case: "Jab X ho, toh Y karo" automations
Tech: n8n workflows (email, sheets, notifications)
Example: "Jab form bhar, toh WhatsApp pe alert aaye"
Delivery: <30 minutes

NOT IN MVP (explicit backlog):
  - Voice bots
  - Social media automation
  - Custom AI model training
  - Mobile app development
```

### Domain Router Logic
```python
# Claude API call to classify problem
prompt = """
User problem: {user_input}
Classify into exactly one: whatsapp_bot | data_analysis | workflow_automation
If unclear, return: needs_clarification + what question to ask
Return JSON: {domain, confidence, extracted_params, clarification_question}
"""
# If confidence < 70%: ask clarifying question before routing
```

---

## 4. Self-Healing System (MVP = Alert + Suggested Fix)

### Error Detection Pipeline
```
Every deployed bot runs health checks every 5 minutes:
  - Is n8n workflow active?
  - Did last 10 messages get delivered (Meta receipts)?
  - Any error logs in last 15 minutes?
  - Response time < 30 seconds?

If any check fails → ERROR EVENT fired
```

### Alert + Suggested Fix Flow (MVP)
```
ERROR DETECTED
    ↓
DIAGNOSE (Claude API, 1 call)
  - Analyze error logs
  - Compare to known error patterns
  - Generate suggested fix in plain English
    ↓
ALERT SENT
  - Dashboard: Red alert with error + suggested fix
  - WhatsApp/Email to YOU (platform owner)
  - Bot enters "fallback mode": "Our team is fixing 
    an issue, please call [number]"
    ↓
YOU REVIEW suggested fix (can one-click apply or edit)
    ↓
FIX APPLIED → bot resumes
```

### Auto-Fix Safety Rules
```
- NEVER auto-deploy fixes to production without human approval (MVP)
- Max 3 diagnosis attempts per error event
- If same error recurs after fix: escalate, do NOT retry
- Cycle detection: if error A → fix → error B → fix → error A: STOP, escalate
- Auto-fix rate per template: if >10% of bots using template have errors, flag template for redesign
```

### Phase 2 (post-MVP): Auto-deploy low-risk fixes
```
Low-risk (can auto-deploy):
  - n8n workflow restart
  - Redis session clear
  - Webhook re-registration

High-risk (always human approval):
  - Prompt/flow changes
  - Integration credential changes
  - Any message content changes
```

---

## 5. SaaS Marketplace

### MVP: Static Template Store (3 templates)
```
/marketplace
  ├── /jewelry      — Preview + "Deploy for me" button
  ├── /real-estate  — Preview + "Deploy for me" button  
  └── /coaching     — Preview + "Deploy for me" button

"Deploy for me" → Contact form → You manually set up → ₹ collected
```

### Phase 2: Self-Serve Marketplace
```
/marketplace
  ├── Browse by industry (filter/search)
  ├── Template preview (demo WhatsApp conversation)
  ├── One-click purchase (Razorpay)
  ├── Auto-deploy via bot-factory
  └── Customer reviews + ratings
```

### Template Schema (Database)
```sql
CREATE TABLE templates (
  id UUID PRIMARY KEY,
  name VARCHAR(100),
  industry VARCHAR(50),        -- jewelry, real_estate, coaching
  domain VARCHAR(50),          -- whatsapp_bot, data_analysis, workflow
  tier_required INTEGER,       -- 1, 2, or 3
  description TEXT,
  preview_conversation JSONB,  -- demo chat messages
  n8n_workflow_schema JSONB,   -- base workflow (parameters filled by AI)
  parameters_schema JSONB,     -- what AI needs to fill in
  node_count INTEGER,          -- must be <= tier limit
  price_setup INTEGER,         -- in rupees
  price_monthly INTEGER,
  is_active BOOLEAN,
  is_first_party BOOLEAN,      -- only TRUE for MVP
  created_at TIMESTAMP
);
```

---

## 6. Data Models

```sql
-- Customers (businesses using the platform)
CREATE TABLE customers (
  id UUID PRIMARY KEY,
  business_name VARCHAR(200),
  owner_name VARCHAR(100),
  phone VARCHAR(15),           -- their WhatsApp number
  email VARCHAR(200),
  tier INTEGER DEFAULT 1,
  razorpay_subscription_id VARCHAR(100),
  status VARCHAR(20),          -- active, suspended, cancelled
  created_at TIMESTAMP
);

-- Bots (deployed AI agents)
CREATE TABLE bots (
  id UUID PRIMARY KEY,
  customer_id UUID REFERENCES customers(id),
  template_id UUID REFERENCES templates(id),
  domain VARCHAR(50),
  whatsapp_number VARCHAR(15),
  n8n_workflow_id VARCHAR(100),
  parameters JSONB,            -- filled template params
  status VARCHAR(20),          -- generating, active, error, suspended
  error_count INTEGER DEFAULT 0,
  last_health_check TIMESTAMP,
  created_at TIMESTAMP
);

-- Conversations (WhatsApp messages)
CREATE TABLE conversations (
  id UUID PRIMARY KEY,
  bot_id UUID REFERENCES bots(id),
  customer_phone VARCHAR(15),  -- end customer's number
  started_at TIMESTAMP,
  last_message_at TIMESTAMP,
  message_count INTEGER,
  outcome VARCHAR(50),         -- lead_captured, inquiry, dropped
  rating INTEGER               -- from 15-day feedback (1-5)
);

-- Analytics (aggregated daily)
CREATE TABLE analytics_daily (
  id UUID PRIMARY KEY,
  bot_id UUID REFERENCES bots(id),
  date DATE,
  total_conversations INTEGER,
  leads_captured INTEGER,
  avg_rating DECIMAL(3,2),
  error_count INTEGER,
  messages_sent INTEGER
);

-- Errors (for self-healing)
CREATE TABLE bot_errors (
  id UUID PRIMARY KEY,
  bot_id UUID REFERENCES bots(id),
  error_type VARCHAR(100),
  error_details JSONB,
  suggested_fix TEXT,          -- Claude-generated
  status VARCHAR(20),          -- open, fix_applied, escalated
  occurred_at TIMESTAMP,
  resolved_at TIMESTAMP
);

-- Billing overage tracking
CREATE TABLE usage_tracking (
  id UUID PRIMARY KEY,
  customer_id UUID REFERENCES customers(id),
  month DATE,
  conversation_count INTEGER,
  free_limit INTEGER DEFAULT 1000,
  overage_conversations INTEGER,
  overage_charged_paise INTEGER
);
```

---

## 7. Core API Endpoints

```
BOT FACTORY API (Python FastAPI)
POST /api/bots/intake          — Submit business problem
POST /api/bots/generate        — Start bot generation
GET  /api/bots/{id}/status     — Poll generation status
POST /api/bots/{id}/deploy     — Deploy to WhatsApp

WHATSAPP GATEWAY (Node.js)
POST /webhook/meta             — Meta webhook (incoming messages)
GET  /api/sessions/{phone}     — Get conversation session
POST /api/messages/send        — Send outbound message

DASHBOARD API (Node.js)
GET  /api/analytics/{bot_id}   — Bot analytics
GET  /api/errors/{bot_id}      — Error alerts
POST /api/errors/{id}/fix      — Apply suggested fix
GET  /api/billing/summary      — Current billing status
POST /api/feedback/trigger     — Manually trigger 15-day loop

MARKETPLACE
GET  /api/templates            — List templates
GET  /api/templates/{id}       — Template detail + preview
POST /api/templates/{id}/deploy — One-click deploy (Phase 2)
```

---

## 8. MVP Scope (What to Build First)

### Phase 1 MVP (Week 1-2): First Paying Client
```
MUST BUILD:
  ✓ Bot factory: Jewelry template ONLY
  ✓ Intake form (Next.js)
  ✓ Claude API customization (basic)
  ✓ n8n workflow deployment
  ✓ Meta Cloud API webhook
  ✓ Razorpay payment link (manual, not subscription yet)
  ✓ Basic error alerting (email only)

DO NOT BUILD:
  ✗ Full dashboard
  ✗ Marketplace
  ✗ Self-healing
  ✗ Multi-domain
  ✗ Analytics
```

### Phase 2 (Week 3-4): 3 Templates + Dashboard
```
  ✓ Real Estate + Coaching templates
  ✓ Basic analytics dashboard
  ✓ 15-day feedback loop
  ✓ Razorpay subscription (recurring)
  ✓ Error alert dashboard
  ✓ Domain router (WhatsApp bot only)
```

### Phase 3 (Month 2): Factory Mode
```
  ✓ Full autonomous builder (all domains)
  ✓ Data analysis domain
  ✓ Workflow automation domain
  ✓ Self-healing: suggested fix in dashboard
  ✓ Marketplace MVP (static 3 templates)
  ✓ Usage tracking + overage billing
```

### Phase 4 (Month 3+): Scale
```
  ✓ Self-serve marketplace
  ✓ Phase 2 auto-deploy of low-risk fixes
  ✓ Tier 2 + 3 automation features
  ✓ Referral program
```

---

## 9. Acceptance Criteria

| Feature | Criteria | Failure |
|---------|----------|---------|
| Bot generation | <5 min end-to-end | >10 min |
| Error detection | Alert within 5 min | >15 min |
| WhatsApp delivery | 98%+ success rate | <95% |
| Marketplace load | <2 sec on 4G | >4 sec |
| Onboarding completion | 80%+ without support | <60% |

---

## 10. Tech Constraints & Cost Guardrails

```
Claude API: Max $50/month in Phase 1 (hard limit in code)
Railway:    ~$40-80/month for all services
Vercel:     Free tier (frontend)
n8n:        Self-hosted on Railway (~$10/month)
Meta API:   1,000 free conversations/month per number
Razorpay:   2% transaction fee (factor into pricing)

Total infra cost: ~$100-130/month
Break-even: 2-3 Tier 1 clients
```

---

## 11. Compliance & Safety

```
- All generated message content → Meta policy check before deploy
- Customer data: stored in PostgreSQL (Railway, may not be India region)
  → Add DPDPA notice in Terms of Service
- Razorpay + GST: requires registered business entity
- Data retention: conversation logs → 90 days, then archive
- Data export: customers can download their data (CSV) at any time
- Payment failure: 3-day grace → read-only mode → 7-day deactivation
```
